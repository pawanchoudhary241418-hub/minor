"""Idempotent database initialization, catalog/scheme seeding, and demo account setup."""

from __future__ import annotations

import logging
import threading
import uuid
from datetime import datetime

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.database.connection import engine as default_engine
from app.models import auth_session as _auth_session  # noqa: F401
from app.models.business import BusinessIdea, FinancialRecord, SavedBusiness
from app.models.part4 import BusinessPlan
from app.models.support import SupportTicket, SupportTicketActivity
from app.models.user import User
from app.services.business_seed import seed_business_catalog
from app.services.government_schemes import seed_government_schemes
from app.utils.passwords import hash_password

logger = logging.getLogger(__name__)

DEMO_USER_EMAIL = "demo@udyamsetu.in"
DEMO_USER_PASSWORD = "DemoUser@123"
DEMO_USER_NAME = "Rameshwar Sharma"
DEMO_USER_PHONE = "+919876543210"

_init_lock = threading.Lock()
_initialized_urls: set[str] = set()


def seed_demo_account(db: Session) -> User:
    """Create the demo account and sample records if not already present."""
    existing = db.scalar(select(User).where(User.email == DEMO_USER_EMAIL))
    if existing is not None:
        return existing

    demo_user = User(
        full_name=DEMO_USER_NAME,
        email=DEMO_USER_EMAIL,
        phone_number=DEMO_USER_PHONE,
        hashed_password=hash_password(DEMO_USER_PASSWORD),
        is_active=True,
        is_verified=True,
        preferred_language="en",
    )
    db.add(demo_user)
    db.flush()

    dairy = db.scalar(select(BusinessIdea).where(BusinessIdea.slug == "dairy-farming"))
    flour_mill = db.scalar(select(BusinessIdea).where(BusinessIdea.slug == "flour-mill"))

    for idea in (dairy, flour_mill):
        if idea is not None:
            db.add(SavedBusiness(user_id=demo_user.id, business_id=idea.id))

    db.add(
        FinancialRecord(
            user_id=demo_user.id,
            business_idea_id=dairy.id if dairy is not None else None,
            record_type="profit",
            inputs={
                "monthly_revenue": 65000,
                "raw_material_cost": 26000,
                "labor_cost": 8000,
                "utilities_cost": 3500,
                "rent_cost": 4000,
                "other_monthly_expenses": 2500,
            },
            results={
                "monthly_revenue": 65000.0,
                "total_monthly_expenses": 44000.0,
                "monthly_net_profit": 21000.0,
                "profit_margin_percent": 32.31,
            },
        )
    )

    db.add(
        BusinessPlan(
            user_id=demo_user.id,
            business_idea_id=dairy.id if dairy is not None else None,
            title="Gramin Dairy & Chilling Micro-Unit",
            language="en",
            plan_data={
                "business_name": "Gramin Dairy & Chilling Micro-Unit",
                "business_category": "Dairy & Livestock",
                "business_overview": "Small-scale rural milk collection, hygienic chilling, and local household supply serving nearby villages and town retailers.",
                "target_customers": "Nearby village households, local tea stalls, sweet shops, and town dairy cooperatives.",
                "market_opportunity": "Daily recurring household demand for fresh milk and paneer with steady morning and evening collection cycles.",
                "products_services": [
                    "Fresh buffalo and cow milk (retail & cooperative supply)",
                    "Chilled bulk milk and homemade paneer/curd",
                ],
                "required_investment": {
                    "amount": 180000,
                    "source": "user_provided",
                    "basis": "Indicative initial setup estimate for 2-3 milch cattle, cans, and basic chilling.",
                },
                "equipment_requirements": [
                    "Stainless steel milk cans and fat-testing kit",
                    "Chaff cutter and clean shed water arrangement",
                ],
                "estimated_monthly_expenses": {
                    "amount": 44000,
                    "source": "user_provided",
                    "basis": "Estimated green/dry fodder, veterinary care, and transport.",
                },
                "estimated_monthly_revenue": {
                    "amount": 65000,
                    "source": "user_provided",
                    "basis": "Projected daily milk and by-product sales.",
                },
                "estimated_monthly_profit": {
                    "amount": 21000,
                    "source": "calculator",
                    "basis": "Derived from monthly revenue minus monthly operating expenses.",
                },
                "marketing_strategy": "Direct morning/evening household subscription routes and supply agreements with nearby sweet makers.",
                "operational_plan": "Maintain morning/evening milking hygiene, daily feed ratios, fat testing, and scheduled local delivery.",
                "risks_and_challenges": [
                    "Seasonal fodder price spikes in summer",
                    "Livestock health interruptions",
                ],
                "mitigation_strategies": [
                    "Grow seasonal green fodder locally and store dry silage",
                    "Schedule regular veterinary checkups and livestock insurance",
                ],
                "funding_requirements": "Combine personal margin money with bank term loan or Mudra micro-credit after checking current lender terms.",
                "potential_relevant_schemes": [],
                "implementation_roadmap": [
                    "Validate daily village milk demand and cooperative rates",
                    "Prepare ventilated shed, water supply, and fodder stock",
                    "Start local subscriptions and track daily collections",
                ],
                "assumptions": [
                    "All revenue and expense amounts are indicative planning estimates.",
                ],
            },
        )
    )

    ticket = SupportTicket(
        id=uuid.uuid4(),
        reference_number=f"P-{uuid.uuid4().hex[:30]}",
        user_id=demo_user.id,
        subject="Clarification on PMEGP rural margin money norms",
        category="government_schemes",
        description="Looking for guidance on verifying current PMEGP district nodal officer requirements before applying.",
        priority="medium",
        status="open",
    )
    db.add(ticket)
    db.flush()
    ticket.reference_number = f"UDY-{datetime.now().year}-{ticket.sequence_number:05d}"
    db.add(
        SupportTicketActivity(
            ticket_sequence_number=ticket.sequence_number,
            actor_user_id=demo_user.id,
            actor_type="user",
            event_type="created",
            message=ticket.description,
            to_status="open",
            to_priority="medium",
        )
    )

    db.commit()
    return demo_user


def ensure_database_initialized(target_engine: Engine | None = None, *, force: bool = False) -> None:
    """Create schema tables and seed baseline catalog, schemes, and demo user."""
    eng = target_engine or default_engine
    key = str(eng.url)
    if not force and key in _initialized_urls:
        return

    with _init_lock:
        if not force and key in _initialized_urls:
            return
        Base.metadata.create_all(eng)
        session_factory = sessionmaker(bind=eng, autoflush=False, expire_on_commit=False)
        with session_factory() as db:
            seed_business_catalog(db)
            seed_government_schemes(db)
            seed_demo_account(db)
        _initialized_urls.add(key)
        logger.info("Database initialized and seeded")
