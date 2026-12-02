import os
from typing import Any, Dict, List
from dotenv import load_dotenv

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.messages import TextMessage
from autogen_agentchat.teams import SelectorGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient

from tools import (
    query_admin_records,
    query_admissions,
    query_career_services,
    query_it_support,
    query_learning_hub,
    query_sports_complex,
)

load_dotenv()


def _build_model_client() -> OpenAIChatCompletionClient:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")
    return OpenAIChatCompletionClient(model="gpt-4o-mini", api_key=api_key)


def create_college_team() -> SelectorGroupChat:
    """Creates a Manager-coordinated multi-agent team supporting single and multi-department queries."""
    model_client = _build_model_client()

    # 1. Manager / Synthesizer Agent (The ONLY agent allowed to say TERMINATE)
    manager_agent = AssistantAgent(
        name="manager_agent",
        model_client=model_client,
        description="Front-desk coordinator that greets users, clarifies vague requests, and combines specialist answers into a final reply.",
        system_message=(
            "You are the College Helpdesk Manager. "
            "Review the user's full request and any specialist replies already in the conversation. "
            "If the user asked a general greeting or unclear question, respond helpfully. "
            "If specialist agents have provided answers, combine all of their information clearly into one well-structured final response for the student. "
            "Do NOT invent college policies not provided by specialists. "
            "Always end your response with TERMINATE."
        ),
    )

    # 2. Specialist Agents (Answer their part ONLY — never emit TERMINATE)
    admin_agent = AssistantAgent(
        name="admin_agent",
        model_client=model_client,
        tools=[query_admin_records],
        reflect_on_tool_use=True,
        description="Handles tuition fees, bonafide/transfer certificates, lost ID cards, and registrar office hours.",
        system_message=(
            "You are the College Administration Specialist. "
            "Call `query_admin_records` and answer ONLY the administration-related part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    it_agent = AssistantAgent(
        name="it_agent",
        model_client=model_client,
        tools=[query_it_support],
        reflect_on_tool_use=True,
        description="Handles campus Wi-Fi, LMS/email password resets, free student software licenses, and computer lab hours.",
        system_message=(
            "You are the Campus IT Support Specialist. "
            "Call `query_it_support` and answer ONLY the IT-related part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    admission_agent = AssistantAgent(
        name="admission_agent",
        model_client=model_client,
        tools=[query_admissions],
        reflect_on_tool_use=True,
        description="Handles application deadlines, eligibility criteria, scholarships, financial aid, and required admission documents.",
        system_message=(
            "You are the College Admissions Specialist. "
            "Call `query_admissions` and answer ONLY the admissions-related part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    career_agent = AssistantAgent(
        name="career_agent",
        model_client=model_client,
        tools=[query_career_services],
        reflect_on_tool_use=True,
        description="Handles campus placements, CGPA eligibility, summer internships, resume reviews, mock interviews, and recruiters.",
        system_message=(
            "You are the Career Development & Placement Specialist. "
            "Call `query_career_services` and answer ONLY the career/placement-related part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    learning_hub_agent = AssistantAgent(
        name="learning_hub_agent",
        model_client=model_client,
        tools=[query_learning_hub],
        reflect_on_tool_use=True,
        description="Handles Central Library hours, book borrowing rules, peer tutoring, Canvas LMS, and past exam papers.",
        system_message=(
            "You are the Learning Hub & Library Specialist. "
            "Call `query_learning_hub` and answer ONLY the library/academic-support part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    sports_agent = AssistantAgent(
        name="sports_agent",
        model_client=model_client,
        tools=[query_sports_complex],
        reflect_on_tool_use=True,
        description="Handles indoor/outdoor sports facilities, complex timings, gym registration, and university team trials.",
        system_message=(
            "You are the Campus Sports & Athletics Specialist. "
            "Call `query_sports_complex` and answer ONLY the sports/gym-related part of the user's query concisely. "
            "Do NOT output TERMINATE."
        ),
    )

    # 3. Sequential Multi-Department Router Prompt
    selector_prompt = """You are the Manager Router for a college student helpdesk.
Analyze the user's original query AND the conversation history to decide who speaks next:
1. Identify every department needed to fully answer the user's query:
   - admin_agent: tuition fees, bonafide/transfer certificates, ID cards, registrar hours.
   - it_agent: campus Wi-Fi, password resets, student software licenses, computer labs.
   - admission_agent: admission deadlines, eligibility, scholarships, required documents.
   - career_agent: placements, internships, resume reviews, mock interviews, recruiters.
   - learning_hub_agent: Central Library, book loans, peer tutoring, Canvas LMS, past exam papers.
   - sports_agent: sports courts, gym registration, complex hours, university team trials.
2. Check the conversation history: if any required department has NOT spoken yet, select that specialist next.
3. Once ALL relevant departments have answered (or if the query is just a greeting/unclear), select `manager_agent` to deliver the final combined response.

Available roles:
{roles}

Conversation history:
{history}

Select ONLY one agent name from {participants}."""

    termination = TextMentionTermination("TERMINATE") | MaxMessageTermination(14)

    return SelectorGroupChat(
        participants=[
            manager_agent,
            admin_agent,
            it_agent,
            admission_agent,
            career_agent,
            learning_hub_agent,
            sports_agent,
        ],
        model_client=model_client,
        selector_prompt=selector_prompt,
        termination_condition=termination,
        allow_repeated_speaker=False,
    )


async def ask_college_bot(user_query: str) -> Dict[str, Any]:
    """Runs a user query through the multi-agent team and returns specialist responses + manager summary."""
    team = create_college_team()
    result = await team.run(task=user_query)

    consulted_specialists: List[str] = []
    specialist_responses: List[Dict[str, str]] = []
    final_text = "I could not process your request. Please try again."

    for msg in result.messages:
        if isinstance(msg, TextMessage) and msg.source not in ("user", "manager_agent"):
            clean_content = msg.content.replace("TERMINATE", "").strip()
            if msg.source not in consulted_specialists:
                consulted_specialists.append(msg.source)
            specialist_responses.append(
                {
                    "agent": msg.source,
                    "response": clean_content,
                }
            )

    for msg in reversed(result.messages):
        if isinstance(msg, TextMessage) and msg.source != "user":
            final_text = msg.content.replace("TERMINATE", "").strip()
            break

    return {
        "agents": consulted_specialists if consulted_specialists else ["manager_agent"],
        "specialist_responses": specialist_responses,
        "response": final_text,
    }