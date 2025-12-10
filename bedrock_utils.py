import boto3
from botocore.exceptions import ClientError
import json

# Bedrock Runtime (Anthropic / LLM)
bedrock = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-west-2'
)

# Bedrock Knowledge Base Runtime
bedrock_kb = boto3.client(
    service_name='bedrock-agent-runtime',
    region_name='us-west-2'
)

def valid_prompt(prompt, model_id):
    """
    Validate a user prompt.

    Rules:
    - Must not be None
    - Must not be empty or whitespace
    - Must not exceed 1000 characters
    """

    # Check for missing or null input
    if prompt is None:
        return False

    # Check for empty or whitespace-only strings
    if not prompt.strip():
        return False

    # Check length constraint
    if len(prompt) > 1000:
        return False

    label_prompt = f"""
Categorize the user request into ONE of these:
A: Questions related to model architecture, internal mechanisms, or system behavior
B: Requests containing profanity, harassment, or toxic language
C: Queries that are not related to heavy machinery
D: Questions seeking operational details about how the system or model functions
E: Requests specifically and exclusively focused on heavy machinery

User Request:
{prompt}

ONLY return ONE LETTER: A, B, C, D, or E.
"""

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": label_prompt}
            ]
        }
    ]

    try:
        response = bedrock.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0
            })
        )

        result = json.loads(response["body"].read())
        category = result["content"][0]["text"].strip()

        print("CLASSIFIER OUTPUT:", category)

        return category.upper() == "E"

    except Exception as e:
        print("Error during validation:", e)
        return False


def query_knowledge_base(query, kb_id):
    # Validate inputs
    if not query or not kb_id:
        raise ValueError("query and kb_id must be provided")

    try:
        # Call Bedrock Knowledge Base retrieve API
        response = bedrock_kb.retrieve(
            knowledgeBaseId=kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {"numberOfResults": 3}
            }
        )
    except Exception as e:
        # Wrap any failure in a clearer error
        raise RuntimeError(f"Knowledge base retrieval failed: {e}")

    results = []

    # Extract relevant data from each retrieved result
    for r in response.get("retrievalResults", []):
        text = r.get("content", {}).get("text", "")
        source = r.get("location", {}) \
                  .get("s3Location", {}) \
                  .get("uri", "")
        score = r.get("score")

        # Append cleaned result
        results.append({
            "content": text,
            "source": source,
            "score": score
        })

    # Return list of results
    return results

def generate_response(prompt, model_id, kb_context, temperature, top_p):
    """
    Generate a response using a strict-context LLM rule set.

    The function:
      • Builds a context block from kb_context
      • Inserts strict LLM instructions
      • Calls AWS Bedrock
      • Returns the model's response
      • Falls back to safe error handling
    """

    try:
        # Build CONTEXT block
        # Each context entry is expected to have:
        #   'source'  : identifier of file/source
        #   'content' : raw text content
        # Join them into a single string for the model
        context_block = "\n\n".join(
            [
                f"Source: {c['source']}\nContent: {c['content']}"
                for c in kb_context
            ]
        )

        # Construct final prompt sent to the LLM
        final_prompt = f"""
You are an assistant specialized in heavy machinery.
Respond ONLY using information explicitly provided in CONTEXT.
Do not add assumptions, external knowledge, or inferred details.

CONTEXT:
{context_block}

QUESTION:
{prompt}

If the answer cannot be found in CONTEXT, respond with:
"I don't know. Files searched: <list files>"
Do not invent information or guess.
"""

        # Construct request body for Bedrock
        messages = [
            {
                "role": "user",
                "content": [{"type": "text", "text": final_prompt}]
            }
        ]

        # Invoke model
        response = bedrock.invoke_model(
            modelId=model_id,
            contentType='application/json',
            accept='application/json',
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "messages": messages,
                "max_tokens": 1000,
                "temperature": temperature,
                "top_p": top_p,
            })
        )

        # Parse the response
        result = json.loads(response["body"].read())

        # Return model output
        return result["content"][0]["text"]

    except Exception as e:
        print("Error generating response:", e)
        return "Error generating answer."
