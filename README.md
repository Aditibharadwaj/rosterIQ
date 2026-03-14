# RosterIQ – Memory-Driven Provider Roster Intelligence Agent

**An AI-powered operational intelligence system for analyzing healthcare provider roster pipelines.**

---

# Project Overview

Healthcare systems process thousands of **provider roster files** through complex pipelines consisting of multiple validation and transformation stages. When these pipelines fail or slow down, it can negatively impact **provider data transaction success rates across markets**.

RosterIQ acts as an **AI-driven operations analyst** capable of:

 Analyzing **pipeline-level operational data**  
 Correlating it with **market-level performance metrics**  
 Remembering past investigations using memory systems  
 Fetching external context using web search  
 Generating visual insights and operational reports  

The system transforms **raw operational datasets into actionable insights** that help operations teams identify issues faster and take corrective actions.

---

#  Key Idea Behind the Solution

The key idea behind RosterIQ is to transform static operational datasets into a **memory-driven diagnostic intelligence system**.

Instead of simply querying data, the system behaves like an **operations analyst that continuously learns from past investigations and reasons across multiple layers of operational data**.

Traditional monitoring systems analyze **pipeline logs and transaction metrics independently**, which makes it difficult to identify the real causes of operational issues.

RosterIQ solves this by integrating three core capabilities.

---

##  Cross-Layer Operational Reasoning

The system connects **file-level pipeline diagnostics** with **market-level transaction performance metrics**.

 **Dataset 1 – Roster Processing Details**

This dataset contains detailed information about **individual roster operations**, including:

- pipeline stages  
- stage durations  
- health indicators  
- failure conditions  

 **Dataset 2 – Aggregated Operational Metrics**

This dataset contains **market-level transaction outcomes**, including:

- transaction success counts  
- failure counts  
- retry success rates  
- overall success percentages  

By correlating stage health, processing durations, retry behavior, and market success rates, the agent can identify **causal relationships between operational failures and business outcomes**.

For example, if a market shows declining transaction success rates, the system can analyze the roster operations for that state and determine whether files are stuck at specific pipeline stages, experiencing abnormal processing delays, or failing validation checks.

This cross-layer reasoning enables **root-cause analysis across datasets**, allowing operations teams to trace high-level performance issues back to specific pipeline bottlenecks.

---

##  Memory-Driven Intelligence

Operational investigations rarely occur in isolation. Many issues repeat across organizations, markets, or time periods.

To capture this continuity, RosterIQ implements a **three-layer memory architecture**.

###  Episodic Memory

Stores past investigations, queries, and diagnostic results.

This allows the system to:

- recall previous analyses  
- track operational changes over time  
- detect recurring pipeline issues  

---

###  Procedural Memory

Stores reusable **diagnostic workflows** that the agent can execute when analyzing operational data.

Examples include:

- identifying stuck roster operations  
- generating market health reports  
- analyzing retry effectiveness  

---

###  Semantic Memory

Stores domain knowledge about the healthcare roster processing pipeline, including:

- pipeline stage definitions  
- operational status codes  
- meaning of health indicators  
- healthcare data terminology  

This knowledge allows the agent to provide **interpretable explanations while analyzing the data**.

---

#  System Architecture

The architecture of RosterIQ consists of four major layers.

1 **User Interaction Layer**  
2 **LLM Agent Layer**  
3 **Memory Architecture**  
4 **Tool and Data Layer**

The user provides a natural language query, which is processed by the **LLM agent**.  
The agent retrieves relevant information from memory, invokes analytical tools, and produces insights based on the operational datasets.

---

## System Architecture Diagram

```
User Query
     │
     ▼
 LLM Agent (Llama-3.1-8B-Instant)
     │
     ▼
 Memory Layer
 ├ Episodic Memory
 ├ Procedural Memory
 └ Semantic Memory
     │
     ▼
 Tool Layer
 ├ Data Analysis Tools
 ├ Visualization Tools
 ├ Web Search Tool
 └ Report Generator
     │
     ▼
Operational Datasets
```

---

# Operational Data Flow

RosterIQ processes two datasets that represent **different layers of healthcare roster processing**.

### Dataset 1 – Roster Processing Details

Contains **file-level pipeline execution data**, including:

- pipeline stage names  
- stage durations  
- health flags  
- retry attempts  
- failure indicators  

This dataset allows the system to analyze **how each roster file moves through the pipeline**.

---

### Dataset 2 – Aggregated Operational Metrics

Contains **market-level operational performance metrics**, including:

- transaction success counts  
- transaction failure counts  
- retry success rates  
- overall success percentages  

This dataset represents the **business-level outcome of pipeline operations**.

By connecting these datasets, the system can link **pipeline performance with business impact**.

---

#  Tools Used

RosterIQ integrates several analytical tools that extend the reasoning capabilities of the LLM.

### Data Analysis Tools
Used for querying and analyzing datasets using **Pandas and DuckDB**.

###Visualization Tools
Used to generate charts such as:

- pipeline stage health heatmaps  
- stage duration anomaly charts  
- market success rate trends  
- retry effectiveness charts  

### Web Search Tool
Retrieves external information about:

- healthcare regulations  
- provider organizations  
- compliance standards  

### Operational Report Generator
Generates structured **Pipeline Health Reports** summarizing operational insights.

---

# Technology Stack

| Component | Technology |
|----------|------------|
| LLM | Llama-3.1-8B-Instant |
| Agent Framework | LangChain |
| Vector Database | ChromaDB |
| Data Processing | Pandas, DuckDB |
| Visualization | Plotly |
| Web Search | Tavily API |
| Development | Google Colab |

---

#  Project Structure

```
RosterIQ/
├── config.py                  # Centralised paths & settings
├── requirements.txt
├── .env.example
│
├── agent/
│   ├── agent.py               # LangChain agent + AgentWrapper
│   └── prompts.py
│
├── memory/
│   ├── episodic_memory.py     # Persistent ChromaDB
│   ├── procedural_memory.py   # Diagnostic procedure registry
│   └── semantic_memory.py     # Domain knowledge lookup
│
├── tools/
│   ├── data_tools.py          # CSV query & analytics
│   ├── visualization_tools.py # Plotly chart generators
│   ├── web_search_tool.py     # Tavily web search
│   ├── semantic_tool.py       # Term explanation tool
│   └── procedural_tools.py    # Named diagnostic procedures
│
├── monitoring/
│   └── logger.py              # Activity log
│
├── app/
│   └── main.py                # Streamlit frontend
│
├── data/                    
│   ├── roster_processing_details.csv
│   └── aggregated_operational_metrics.csv
│
├── knowledge/
│   └── pipeline_knowledge.json
│
└── procedures/
    └── diagnostic_procedures.json
```

---

## Setup

```bash
# 1. Clone & enter project
git clone <your-private-repo>
cd RosterIQ

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY and TAVILY_API_KEY

# 5. Place dataset CSVs in data/
#    data/roster_processing_details.csv
#    data/aggregated_operational_metrics.csv

# 6. Run the Streamlit app
streamlit run app/main.py
```

## Environment Variables

| Variable        | Description                  |
|-----------------|------------------------------|
| `GROQ_API_KEY`  | Groq API key (free tier)     |
| `TAVILY_API_KEY`| Tavily web search API key    |

## Memory Architecture

| Type        | Implementation              | Persistence |
|-------------|-----------------------------|-------------|
| Episodic    | ChromaDB PersistentClient   | Disk        |
| Procedural  | In-memory PROCEDURES dict   | Session     |
| Semantic    | JSON knowledge base + FAISS | Disk        |


# Future Improvements

Potential improvements for RosterIQ include:

- proactive monitoring and automated anomaly alerts  
- multi-agent architecture for specialized analysis  
- real-time operational dashboards  
- predictive failure detection using machine learning models  

These improvements could further strengthen the system's ability to support **large-scale healthcare operations monitoring**.

---

# Team Members

- Aditi B R
- Ansul 
- Vaishnavi Kolgane  

---

