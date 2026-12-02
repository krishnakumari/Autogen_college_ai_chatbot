# 🎓 Multi-Agent College AI Helpdesk (AutoGen + Streamlit)

A Manager-routed multi-agent student support chatbot built with **Microsoft AutoGen (`autogen-agentchat`)** and **Streamlit**. A central Helpdesk Manager dynamically routes incoming student queries to one or more specialized college department agents, retrieves grounded answers from local JSON/PDF department knowledge bases, and compiles a unified response.

---

## 🏗️ System Architecture

The application uses AutoGen's `SelectorGroupChat` to coordinate a front-desk **Manager Agent** and six **Department Specialist Agents**:

```text
                        ┌─────────────────────────┐
                        │     Streamlit UI        │
                        │        (app.py)         │
                        └────────────┬────────────┘
                                     │
                                     ▼
                     ┌───────────────────────────────┐
                     │  SelectorGroupChat Router     │
                     │  & Helpdesk Manager Agent     │
                     └───────────────┬───────────────┘
                                     │
         ┌───────────────┬───────────┼───────────┬───────────────┐
         ▼               ▼           ▼           ▼               ▼
   ┌───────────┐   ┌───────────┐ ┌───────────┐ ┌───────────┐   ┌───────────┐
   │   Admin   │   │    IT     │ │ Admission │ │  Career   │   │  Learning │ ... (+ Sports)
   │   Agent   │   │   Agent   │ │   Agent   │ │   Agent   │   │ Hub Agent │
   └─────┬─────┘   └─────┬─────┘ └─────┬─────┘ └─────┬─────┘   └─────┬─────┘
         │               │             │             │               │
         ▼               ▼             ▼             ▼               ▼
   [admin.json]     [it.json]   [admission.*]  [career.json]  [learning_hub.*]
