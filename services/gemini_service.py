from typing import Literal

from langchain_google_genai import (
    ChatGoogleGenerativeAI
)
from pydantic import BaseModel, Field

from config import Config


class EmailAnalysis(BaseModel):
    summary: str = Field(
        description=(
            "Email summary containing no more "
            "than 40 words."
        )
    )

    urgency: Literal[
        "LOW",
        "MEDIUM",
        "HIGH"
    ] = Field(
        description="Urgency level of the email."
    )

    draft_reply: str = Field(
        description=(
            "Short and professional draft reply."
        )
    )


def analyze_email(
    sender_name,
    sender_email,
    subject,
    email_body
):
    if not Config.GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing from .env"
        )

    model = ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        api_key=Config.GEMINI_API_KEY,
        vertexai=False,
        max_retries=3
    )

    structured_model = (
        model.with_structured_output(
            schema=EmailAnalysis.model_json_schema(),
            method="json_schema"
        )
    )

    prompt = f"""
You are an intelligent email-assistant agent.

Analyse the following email.

Sender name: {sender_name}
Sender email: {sender_email}
Subject: {subject}

Email:
{email_body}

Tasks:
1. Summarise the email in no more than 40 words.
2. Classify urgency as LOW, MEDIUM or HIGH.
3. Prepare a short and professional draft reply.
4. Do not claim that the reply has been sent.
5. Do not invent information.
6. If this is an automated notification, state
   that no reply is required.
""".strip()

    result = structured_model.invoke(
        prompt
    )

    analysis = EmailAnalysis.model_validate(
        result
    )

    return analysis.model_dump()