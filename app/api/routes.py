from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from openai import APIError, APITimeoutError
from sqlalchemy import select

from app.schemas import (
    EmailRequest,
    EmailTriageRecordResponse,
)
from app.database import get_db
from app.models import Email
from app.services.llm_triage import triage_with_llm

router = APIRouter()


@router.post(
    "/emails/triage",
    response_model=EmailTriageRecordResponse
)
def triage_email(
    email: EmailRequest,
    db: Session = Depends(get_db)
) -> EmailTriageRecordResponse:

    # Step 1: Get classification from the LLM
    try:
        result = triage_with_llm(email)

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Email triage timed out. Please try again."
        )

    except APIError:
        raise HTTPException(
            status_code=502,
            detail="Email triage provider is temporarily unavailable."
        )

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Email triage did not produce a usable result."
        )

    # Step 2: Create a database record
    db_email = Email(
        sender=email.sender,
        subject=email.subject,
        body=email.body,
        category=result.category,
        priority=result.priority,
        summary=result.summary
    )

    # Step 3: Save the record
    try:
        db.add(db_email)
        db.commit()
        db.refresh(db_email)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save email to the database."
        )

    return db_email

@router.get("/emails",response_model=list[EmailTriageRecordResponse])
def get_emails(
    db: Session = Depends(get_db),
    limit: int = Query(default=20,ge=1,le=100),
    offset: int = Query(default=0,ge=0),
    category: Literal["work","personal"] | None = None,
    priority: Literal["high","normal"] | None = None,
):
    statement = select(Email)
    
    if category is not None:
        statement = statement.where(
            Email.category == category
        )
        
    if priority is not None:
        statement = statement.where(
            Email.priority == priority
        )
        
    statement = (
        statement
        .order_by(Email.created_at.desc(), Email.id.desc())
        .limit(limit)
        .offset(offset)
    )    
    
    emails = db.scalars(statement).all()
    return emails

