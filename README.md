# **Intelligent Document Querying System**

### **End-to-End RAG Pipeline Using AWS Bedrock, Aurora PostgreSQL Serverless, and Amazon S3**

**Udacity AWS AI Engineer Nanodegree – Capstone Project**

## **Overview**

This project implements a complete Retrieval-Augmented Generation (RAG) system that enables users to query heavy-machinery PDF specification sheets using natural language.

It integrates:

* **Amazon Bedrock** (LLMs + Knowledge Bases)
* **Aurora PostgreSQL Serverless** with pgvector
* **Amazon S3** for document storage
* **Terraform** for full infrastructure automation
* **Streamlit** as an interactive front-end
* **Python** for retrieval, prompt validation, and LLM orchestration

The system covers document ingestion, embedding, vector storage, retrieval, prompt safety validation, and grounded answer generation with source citations.

## **Features**

### **End-to-End RAG Pipeline**

Embeds PDFs, stores vectors, retrieves relevant context, and generates grounded answers.

### **Bedrock Knowledge Base Integration**

Managed ingestion, embedding, and semantic search with Aurora PostgreSQL as the vector store.

### **Streamlit Chat Interface**

User-friendly interface supporting model selection, KB ID configuration, and interactive responses.

### **Prompt Safety Validator**

Classifies user queries into categories (A–E), allowing only domain-relevant questions.

### **Infrastructure as Code**

VPC, Aurora, S3, IAM roles, and the Bedrock Knowledge Base are provisioned using Terraform.

### **Document Source Citations**

LLM answers include references to the retrieved S3 documents.

## **Architecture**

```
               ┌─────────────────────────┐
               │        Streamlit         │
               │       (User Query)       │
               └─────────────┬───────────┘
                             ▼
                   Prompt Validation
                             ▼
               ┌─────────────────────────┐
               │    Bedrock Knowledge    │
               │          Base           │
               └─────────────┬───────────┘
                             ▼
     S3 (PDFs) ─────► Embeddings ─────► Aurora PostgreSQL
                             ▼
                     Bedrock LLM (Claude)
                             ▼
                   Grounded Final Answer
```

---

## **Project Structure**

```
project/
│
├── app.py                  # Streamlit UI
├── bedrock_utils.py        # Retrieval, validation, LLM logic
├── requirements.txt
│
├── stack1/                 # Terraform: VPC, Aurora, S3, IAM
├── stack2/                 # Terraform: Knowledge Base
├── modules/                # Terraform modules
│
├── scripts/
│   ├── aurora_sql.sql      # pgvector schema & extensions
│   └── upload_s3.py        # Upload PDFs to S3
│
└── spec-sheets/            # PDF documents
```

## **Getting Started**

### **1. Clone the repository**

```bash
git clone <your_repo_url>
cd <your_repo>
```

### **2. Create a Python virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### **3. Deploy Stack 1 (VPC + Aurora + S3)**

```bash
cd stack1
terraform init
terraform apply
```

Record the outputs:

* Aurora endpoint
* Aurora ARN
* Secrets Manager ARN
* S3 bucket name

### **4. Prepare Aurora PostgreSQL**

Run:

```
scripts/aurora_sql.sql
```

using **AWS RDS Query Editor**.

### **5. Deploy Stack 2 (Bedrock Knowledge Base)**

```bash
cd ../stack2
terraform init
terraform apply
```

Record the **Knowledge Base ID**.

### **6. Upload PDFs to S3**

```bash
python scripts/upload_s3.py
```

### **7. Configure Streamlit**

Create:

```
.streamlit/secrets.toml
```

With:

```toml
[aws]
aws_access_key_id="YOUR_KEY"
aws_secret_access_key="YOUR_SECRET"
region="us-east-1"
```

### **8. Run the application**

```bash
streamlit run app.py
```

## **Example Queries**

### **Valid domain questions:**

* What is the operating weight of the DT1000?
* Which excavator has the largest bucket capacity?
* What engine type does the X950 use?

### **Invalid queries blocked by safety filter:**

* Model architecture or internal operations (Category A)
* Abusive or toxic content (Category B)
* Non-machinery related topics (Category C)

---

## **Technology Stack**

| Category           | Technologies                            |
| ------------------ | --------------------------------------- |
| **Cloud**          | Amazon Bedrock, Bedrock Knowledge Bases |
| **Storage**        | Amazon S3                               |
| **Database**       | Aurora PostgreSQL Serverless, pgvector  |
| **Infrastructure** | Terraform                               |
| **Programming**    | Python                                  |
| **Frontend**       | Streamlit                               |
| **Security**       | IAM, Secrets Manager                    |

---

## **Cleanup Instructions**

To remove all AWS resources and prevent charges:

```bash
cd stack2
terraform destroy
```

```bash
cd ../stack1
terraform destroy
```

## **Project Context**

This project was developed as the final assignment for the **Udacity AWS AI Engineer Nanodegree**.

It demonstrates mastery in:

* Building RAG pipelines
* Designing cloud-native AI systems
* Vector database implementation
* Prompt engineering and input validation
* Infrastructure-as-Code
* Full-stack AI application development

## **License**

This project is distributed under the **MIT License**.