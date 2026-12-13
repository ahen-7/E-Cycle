
from datetime import date
from decimal import Decimal
import os
import secrets
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Dict, List, Literal, Optional
from urllib.parse import urlparse
import json
from database import (
    DatabaseIntegrityError,
    connect,
    create_database as initialize_database,
    current_timestamp_expression,
    insert_returning_id,
    is_postgres_configured,
)
from recovery_engine.assessment_engine import run_assessment
from recovery_engine.ewaste_engine import classify_ewaste, get_ewaste_options
from recovery_engine.privacy_engine import get_privacy_checklist
from recovery_engine.tutorial_engine import recommend_tutorials

app = FastAPI(title="E-CYCLE API")

_default_cors_origins = ["http://localhost:5173"]
_cors_origins_setting = os.getenv("ECYCLE_CORS_ORIGINS", "")
_cors_origins = [
    origin.strip().rstrip("/")
    for origin in _cors_origins_setting.split(",")
    if origin.strip()
]
if not _cors_origins:
    _cors_origins = _default_cors_origins
if "*" in _cors_origins:
    raise ValueError("ECYCLE_CORS_ORIGINS must contain explicit origins, not '*'.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_default_db_path = Path(__file__).resolve().parent / "e_cycle.db"
_configured_db_path = os.getenv("ECYCLE_DB_PATH", "").strip()
DB_PATH = (
    Path(_configured_db_path).expanduser()
    if _configured_db_path
    else _default_db_path
).resolve()
if not is_postgres_configured():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def create_database():
    initialize_database(sqlite_path=DB_PATH)


create_database()


# Device input structure
class Device(BaseModel):
    device_type: str
    brand: str
    model: str
    age_years: float = Field(ge=0)
    condition: str
    status: str
    notes: str = ""

# FEATURE 2: Assessment input structure
class AssessmentRequest(BaseModel):
    device_type: str
    symptoms: str = Field(min_length=5, max_length=2000)

# FEATURE 3: Tutorial recommendation input structure
class TutorialRequest(BaseModel):
    device_type: Literal["mobile", "laptop"]
    skill_level: Optional[str] = None
    intended_outcome: Optional[str] = None
    problem: Optional[str] = Field(default=None, max_length=80)
    symptom_description: Optional[str] = Field(default=None, max_length=500)

# FEATURE 4: Data privacy checklist input structure
class PrivacyChecklistRequest(BaseModel):
    action: Literal[
        "repair_handover",
        "resale",
        "recycling",
        "component_recovery"
    ]
    completed_items: List[str] = Field(default_factory=list)

# FEATURE 5: Component exchange input structures
class ComponentListingRequest(BaseModel):
    component_name: str = Field(min_length=2, max_length=120)
    source_device: str = Field(min_length=2, max_length=160)
    specifications: Dict[str, str] = Field(default_factory=dict)
    condition: Literal["Working", "Untested", "For parts", "Damaged", "Unknown"]
    image_urls: List[str] = Field(default_factory=list)
    owner_name: str = Field(min_length=1, max_length=80)
    location: str = Field(default="", max_length=120)
    hazardous: bool = False


class ComponentSearchRequest(BaseModel):
    query: str = Field(default="", max_length=160)
    location: str = Field(default="", max_length=120)
    prioritize_local: bool = True
    specifications: Dict[str, str] = Field(default_factory=dict)


class ComponentExchangeRequestCreate(BaseModel):
    requester_name: str = Field(min_length=1, max_length=80)
    message: str = Field(default="", max_length=1000)


class ComponentExchangeDecision(BaseModel):
    decision: Literal["accept", "decline"]
    actor_name: str = Field(min_length=1, max_length=80)


class ComponentLifecycleUpdate(BaseModel):
    status: Literal["Exchanged", "Reused"]
    actor_name: str = Field(min_length=1, max_length=80)

# FEATURE 6: E-waste classification input structure
class EWasteClassificationRequest(BaseModel):
    item_type: Literal[
        "mobile_phone",
        "laptop",
        "charger_adapter",
        "cables_accessories",
        "battery"
    ]
    condition: str = Field(default="normal", max_length=80)

# FEATURE 7: Community recovery input structures
CommunityEwasteCategory = Literal[
    "mobile_phones",
    "laptops",
    "chargers_adapters",
    "cables_accessories",
    "batteries",
    "other_electronics"
]


class CommunityDriveProposal(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    location: str = Field(min_length=3, max_length=200)
    starts_on: date
    ends_on: Optional[date] = None
    accepted_categories: List[CommunityEwasteCategory]
    organiser_name: str = Field(min_length=2, max_length=100)
    organiser_type: Literal["Individual", "Institution"]


class CommunityDriveInterest(BaseModel):
    participant_id: UUID


class CommunityDriveStatusUpdate(BaseModel):
    status: Literal["Verified", "Completed"]
    admin_name: str = Field(min_length=2, max_length=100)
    evidence: str = Field(min_length=8, max_length=1500)


class CommunityContributionRequest(BaseModel):
    participant_id: UUID
    drive_id: Optional[int] = Field(default=None, gt=0)
    category: CommunityEwasteCategory
    quantity: Decimal = Field(gt=0, le=1000000)
    unit: Literal["items", "kg"]


class CommunityContributionVerification(BaseModel):
    admin_name: str = Field(min_length=2, max_length=100)
    evidence: str = Field(min_length=8, max_length=1500)


class CommunityMilestoneProposal(BaseModel):
    participant_id: UUID
    title: str = Field(min_length=3, max_length=120)
    metric_name: str = Field(min_length=2, max_length=80)
    metric_value: float = Field(gt=0, le=100000000)
    metric_unit: Literal["kg", "items", "drives", "participants"]
    evidence_note: str = Field(min_length=8, max_length=1200)


class CommunityMilestoneVerification(BaseModel):
    admin_name: str = Field(min_length=2, max_length=100)
    evidence: str = Field(min_length=8, max_length=1500)


class CommunityKnowledgePostRequest(BaseModel):
    participant_id: UUID
    category: Literal[
        "Repair",
        "Reuse",
        "Component recovery",
        "Responsible recycling"
    ]
    title: str = Field(min_length=3, max_length=120)
    content: str = Field(min_length=20, max_length=3000)


class CommunityKnowledgeReportRequest(BaseModel):
    reporter_id: UUID
    reason: Literal[
        "unsafe_advice",
        "personal_information",
        "spam_or_abuse",
        "other"
    ]


class CommunityKnowledgeModeration(BaseModel):
    admin_name: str = Field(min_length=2, max_length=100)
    status: Literal["Published", "Hidden"]
    note: str = Field(min_length=8, max_length=1200)


# Database connection helper
def get_connection():
    return connect(sqlite_path=DB_PATH)


def _normalise_exchange_text(value):
    return " ".join(str(value).casefold().split())


def _compare_component_specs(listing_specs, requested_specs):
    requested = {
        _normalise_exchange_text(key): _normalise_exchange_text(value)
        for key, value in requested_specs.items()
        if _normalise_exchange_text(key) and _normalise_exchange_text(value)
    }
    if not requested:
        return {
            "status": "not_checked",
            "matched_specifications": [],
            "conflicting_specifications": []
        }

    candidate = {
        _normalise_exchange_text(key): _normalise_exchange_text(value)
        for key, value in listing_specs.items()
    }
    common_keys = requested.keys() & candidate.keys()
    if not common_keys:
        return {
            "status": "unknown",
            "matched_specifications": [],
            "conflicting_specifications": []
        }

    matched = sorted(key for key in common_keys if requested[key] == candidate[key])
    conflicting = sorted(
        key for key in common_keys if requested[key] != candidate[key]
    )
    return {
        "status": "mismatch" if conflicting else "potential_match",
        "matched_specifications": matched,
        "conflicting_specifications": conflicting
    }


def _serialize_component_listing(row, requested_specs=None, location=""):
    specifications = json.loads(row["specifications"])
    listing_location = row["location"] or ""
    requested_location = _normalise_exchange_text(location)
    normalised_location = _normalise_exchange_text(listing_location)
    return {
        "id": row["id"],
        "component_name": row["component_name"],
        "source_device": row["source_device"],
        "specifications": specifications,
        "condition": row["condition"],
        "image_urls": json.loads(row["image_urls"]),
        "owner_name": row["owner_name"],
        "location": listing_location,
        "local_match": bool(
            requested_location and requested_location in normalised_location
        ),
        "hazardous": bool(row["hazardous"]),
        "status": row["status"],
        "trust_label": "User-listed / Untested",
        "inspection_record": None,
        "compatibility": _compare_component_specs(
            specifications, requested_specs or {}
        ),
        "created_at": row["created_at"]
    }


@app.get("/")
def home():
    return {
        "project": "E-CYCLE",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# FEATURE 1: Get all devices
@app.get("/devices")
def get_devices():
    connection = get_connection()

    devices = connection.execute(
        "SELECT * FROM devices ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return [dict(device) for device in devices]


# FEATURE 1: Add a device
@app.post("/devices")
def add_device(device: Device):
    connection = get_connection()

    device_id = insert_returning_id(connection, """
        INSERT INTO devices
        (device_type, brand, model, age_years,
         condition, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        device.device_type,
        device.brand,
        device.model,
        device.age_years,
        device.condition,
        device.status,
        device.notes
    ))

    connection.commit()
    connection.close()

    return {
        "message": "Device added successfully",
        "device_id": device_id
    }


# FEATURE 1: Update a device
@app.put("/devices/{device_id}")
def update_device(device_id: int, device: Device):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE devices
        SET device_type=?, brand=?, model=?, age_years=?,
            condition=?, status=?, notes=?
        WHERE id=?
    """, (
        device.device_type,
        device.brand,
        device.model,
        device.age_years,
        device.condition,
        device.status,
        device.notes,
        device_id
    ))

    connection.commit()
    updated = cursor.rowcount
    connection.close()

    if updated == 0:
        raise HTTPException(status_code=404, detail="Device not found")

    return {"message": "Device updated successfully"}


# FEATURE 1: Delete a device
@app.delete("/devices/{device_id}")
def delete_device(device_id: int):
    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM devices WHERE id=?",
        (device_id,)
    )

    connection.commit()
    deleted = cursor.rowcount
    connection.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Device not found")

    return {"message": "Device deleted successfully"}

# FEATURE 2: AI Device Problem Assessment
@app.post("/assess")
def assess_device(request: AssessmentRequest):

    device_type = request.device_type.strip().lower()
    symptoms = request.symptoms.strip()

    if device_type not in ["mobile", "laptop"]:
        raise HTTPException(
            status_code=400,
            detail="Currently, assessment supports mobile and laptop devices."
        )

    try:
        result = run_assessment(
            device_type,
            symptoms
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Assessment failed: {str(error)}"
        )


# FEATURE 3: Tutorial recommendations
@app.post("/tutorials/recommend")
def recommend_device_tutorials(request: TutorialRequest):
    try:
        result = recommend_tutorials(
            device_type=request.device_type,
            skill_level=request.skill_level,
            intended_outcome=request.intended_outcome,
            problem=request.problem,
            symptom_description=request.symptom_description
        )
        response = {
            "tutorials": result["tutorials"],
            "message": result.get(
                "message",
                "Tutorial recommendations generated successfully."
            )
        }
        if "problem_options" in result:
            response["problem_options"] = result["problem_options"]
        return response
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid tutorial request: {str(error)}"
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Tutorial recommendation failed: {str(error)}"
        )


# FEATURE 4: Data privacy and secure handover checklist
@app.post("/privacy/checklist")
def privacy_checklist(request: PrivacyChecklistRequest):
    try:
        result = get_privacy_checklist(
            action=request.action,
            completed_items=request.completed_items
        )
        if result["status"] in ("invalid_action", "invalid_items"):
            raise HTTPException(
                status_code=400,
                detail=result.get("message", "Invalid privacy checklist request.")
            )

        return {
            "action": result["action"],
            "title": result["title"],
            "checklist": result["checklist"],
            "progress": result["progress"],
            "status": result["status"],
            "privacy_notice": result.get("handover_notice", "")
        }
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Privacy checklist failed: {str(error)}"
        )


# FEATURE 5: Component exchange
@app.post("/components/listings")
def create_component_listing(request: ComponentListingRequest):
    owner_name = request.owner_name.strip()
    component_name = request.component_name.strip()
    source_device = request.source_device.strip()
    if not owner_name or not component_name or not source_device:
        raise HTTPException(
            status_code=400,
            detail="Owner name, component name and source device are required."
        )
    if len(request.image_urls) > 8:
        raise HTTPException(
            status_code=400,
            detail="A listing can include no more than 8 image URLs."
        )
    for image_url in request.image_urls:
        parsed_url = urlparse(image_url.strip())
        if parsed_url.scheme.lower() not in ("http", "https") or not parsed_url.netloc:
            raise HTTPException(
                status_code=400,
                detail="Images must use a valid HTTP or HTTPS URL."
            )

    connection = get_connection()
    try:
        listing_id = insert_returning_id(connection,
            """
            INSERT INTO component_listings
                (component_name, source_device, specifications, condition,
                 image_urls, owner_name, location, hazardous)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                component_name,
                source_device,
                json.dumps(request.specifications),
                request.condition,
                json.dumps([url.strip() for url in request.image_urls]),
                owner_name,
                request.location.strip(),
                int(request.hazardous)
            )
        )
        connection.commit()
        listing_row = connection.execute(
            "SELECT * FROM component_listings WHERE id = ?",
            (listing_id,)
        ).fetchone()
        return {
            "listing": _serialize_component_listing(listing_row),
            "message": "Component listing created. It is user-listed and untested."
        }
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not create component listing: {str(error)}"
        )
    finally:
        connection.close()


@app.post("/components/search")
def search_component_listings(request: ComponentSearchRequest):
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM component_listings ORDER BY id DESC"
        ).fetchall()
    finally:
        connection.close()

    query = _normalise_exchange_text(request.query)
    listings = []
    for row in rows:
        listing = _serialize_component_listing(
            row,
            requested_specs=request.specifications,
            location=request.location
        )
        searchable_text = _normalise_exchange_text(
            " ".join([
                listing["component_name"],
                listing["source_device"],
                listing["condition"],
                listing["location"],
                " ".join(
                    f"{key} {value}"
                    for key, value in listing["specifications"].items()
                )
            ])
        )
        if query and query not in searchable_text:
            continue
        listings.append(listing)

    compatibility_rank = {
        "potential_match": 0,
        "not_checked": 1,
        "unknown": 2,
        "mismatch": 3
    }
    listings.sort(
        key=lambda listing: (
            0 if (
                request.prioritize_local
                and listing["local_match"]
            ) else 1,
            compatibility_rank[listing["compatibility"]["status"]],
            -listing["id"]
        )
    )

    return {
        "listings": listings,
        "message": (
            f"{len(listings)} component listing(s) found."
            if listings
            else "No component listings match these filters."
        )
    }


@app.post("/components/listings/{listing_id}/requests")
def create_component_exchange_request(
    listing_id: int,
    request: ComponentExchangeRequestCreate
):
    requester_name = request.requester_name.strip()
    if not requester_name:
        raise HTTPException(status_code=400, detail="A display name is required.")

    connection = get_connection()
    try:
        listing = connection.execute(
            "SELECT * FROM component_listings WHERE id = ?",
            (listing_id,)
        ).fetchone()
        if listing is None:
            raise HTTPException(status_code=404, detail="Component listing not found.")
        if _normalise_exchange_text(listing["owner_name"]) == _normalise_exchange_text(requester_name):
            raise HTTPException(
                status_code=400,
                detail="You cannot request your own component listing."
            )
        if listing["status"] not in ("Available", "Requested"):
            raise HTTPException(
                status_code=409,
                detail="This component is no longer available for requests."
            )

        duplicate = connection.execute(
            """
            SELECT id FROM component_exchange_requests
            WHERE listing_id = ? AND requester_name = ? AND status = 'Pending'
            """,
            (listing_id, requester_name)
        ).fetchone()
        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="You already have a pending request for this component."
            )

        request_id = insert_returning_id(connection,
            """
            INSERT INTO component_exchange_requests
                (listing_id, requester_name, message)
            VALUES (?, ?, ?)
            """,
            (listing_id, requester_name, request.message.strip())
        )
        connection.execute(
            "UPDATE component_listings SET status = 'Requested' WHERE id = ?",
            (listing_id,)
        )
        connection.commit()
        return {
            "request": {
                "id": request_id,
                "listing_id": listing_id,
                "requester_name": requester_name,
                "status": "Pending"
            },
            "listing_status": "Requested",
            "message": "Exchange request sent to the listing owner."
        }
    except HTTPException:
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not create exchange request: {str(error)}"
        )
    finally:
        connection.close()


@app.get("/components/requests")
def get_component_exchange_requests(user_name: str):
    if not user_name.strip():
        raise HTTPException(status_code=400, detail="A display name is required.")

    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT
                r.id, r.listing_id, r.requester_name, r.message, r.status,
                r.created_at, l.component_name, l.owner_name, l.status AS listing_status
            FROM component_exchange_requests AS r
            JOIN component_listings AS l ON l.id = r.listing_id
            WHERE lower(l.owner_name) = lower(?)
               OR lower(r.requester_name) = lower(?)
            ORDER BY r.id DESC
            """,
            (user_name.strip(), user_name.strip())
        ).fetchall()
        return {
            "requests": [dict(row) for row in rows]
        }
    finally:
        connection.close()


@app.put("/components/requests/{request_id}/decision")
def decide_component_exchange_request(
    request_id: int,
    request: ComponentExchangeDecision
):
    connection = get_connection()
    try:
        connection.begin_write_transaction()
        request_reference = connection.execute(
            "SELECT listing_id FROM component_exchange_requests WHERE id = ?",
            (request_id,)
        ).fetchone()
        if request_reference is None:
            raise HTTPException(status_code=404, detail="Exchange request not found.")

        listing = connection.execute_for_update(
            """
            SELECT owner_name, status
            FROM component_listings
            WHERE id = ?
            """,
            (request_reference["listing_id"],)
        ).fetchone()
        if listing is None:
            raise HTTPException(status_code=404, detail="Exchange request not found.")

        exchange_request = connection.execute_for_update(
            """
            SELECT *
            FROM component_exchange_requests
            WHERE id = ?
            """,
            (request_id,)
        ).fetchone()
        if exchange_request is None:
            raise HTTPException(status_code=404, detail="Exchange request not found.")
        if _normalise_exchange_text(listing["owner_name"]) != _normalise_exchange_text(request.actor_name):
            raise HTTPException(
                status_code=403,
                detail="Only the listing owner can decide this request."
            )
        if exchange_request["status"] != "Pending":
            raise HTTPException(
                status_code=409,
                detail="This request has already been decided."
            )
        if listing["status"] != "Requested":
            raise HTTPException(
                status_code=409,
                detail="This listing is not accepting exchange decisions."
            )

        new_status = "Accepted" if request.decision == "accept" else "Declined"
        connection.execute(
            "UPDATE component_exchange_requests SET status = ? WHERE id = ?",
            (new_status, request_id)
        )
        if request.decision == "accept":
            updated_listing_status = "Reserved"
            connection.execute(
                "UPDATE component_listings SET status = 'Reserved' WHERE id = ?",
                (exchange_request["listing_id"],)
            )
            connection.execute(
                """
                UPDATE component_exchange_requests SET status = 'Declined'
                WHERE listing_id = ? AND status = 'Pending' AND id != ?
                """,
                (exchange_request["listing_id"], request_id)
            )
        else:
            remaining = connection.execute(
                """
                SELECT COUNT(*) AS count FROM component_exchange_requests
                WHERE listing_id = ? AND status = 'Pending'
                """,
                (exchange_request["listing_id"],)
            ).fetchone()["count"]
            if remaining == 0:
                updated_listing_status = "Available"
                connection.execute(
                    "UPDATE component_listings SET status = 'Available' WHERE id = ?",
                    (exchange_request["listing_id"],)
                )
            else:
                updated_listing_status = "Requested"

        connection.commit()
        return {
            "request_id": request_id,
            "status": new_status,
            "listing_status": updated_listing_status,
            "message": (
                "Request accepted. Coordinate the handover directly with the other user."
                if request.decision == "accept"
                else "Exchange request declined."
            )
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not decide exchange request: {str(error)}"
        )
    finally:
        connection.close()


@app.put("/components/listings/{listing_id}/status")
def update_component_listing_status(
    listing_id: int,
    request: ComponentLifecycleUpdate
):
    connection = get_connection()
    try:
        listing = connection.execute(
            "SELECT * FROM component_listings WHERE id = ?",
            (listing_id,)
        ).fetchone()
        if listing is None:
            raise HTTPException(status_code=404, detail="Component listing not found.")
        if _normalise_exchange_text(listing["owner_name"]) != _normalise_exchange_text(request.actor_name):
            raise HTTPException(
                status_code=403,
                detail="Only the listing owner can update this listing."
            )

        allowed_transition = (
            (listing["status"] == "Reserved" and request.status == "Exchanged")
            or (listing["status"] == "Exchanged" and request.status == "Reused")
        )
        if not allowed_transition:
            raise HTTPException(
                status_code=409,
                detail="The requested lifecycle transition is not allowed."
            )

        connection.execute(
            "UPDATE component_listings SET status = ? WHERE id = ?",
            (request.status, listing_id)
        )
        connection.commit()
        return {
            "listing_id": listing_id,
            "status": request.status,
            "message": f"Listing status updated to {request.status} (user-reported)."
        }
    except HTTPException:
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not update component listing: {str(error)}"
        )
    finally:
        connection.close()


# FEATURE 6: E-waste classification and safe disposal guidance
@app.get("/ewaste/options")
def get_ewaste_classification_options():
    return get_ewaste_options()


@app.post("/ewaste/classify")
def classify_e_waste(request: EWasteClassificationRequest):
    try:
        return classify_ewaste(
            item_type=request.item_type,
            condition=request.condition
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"E-waste classification failed: {str(error)}"
        )


# FEATURE 7: Community recovery and participation
_COMMUNITY_CATEGORY_LABELS = {
    "mobile_phones": "Mobile phones",
    "laptops": "Laptops",
    "chargers_adapters": "Chargers and adapters",
    "cables_accessories": "Cables and accessories",
    "batteries": "Batteries",
    "other_electronics": "Other electronics"
}


def _require_community_admin(admin_token):
    configured_token = os.getenv("ECYCLE_COMMUNITY_ADMIN_TOKEN")
    if not configured_token:
        raise HTTPException(
            status_code=503,
            detail="Community administration is not configured."
        )
    if not admin_token or not secrets.compare_digest(
        admin_token,
        configured_token
    ):
        raise HTTPException(
            status_code=403,
            detail="A valid community administrator token is required."
        )


@app.get("/community/admin/review")
def get_community_admin_review(
    admin_token: Optional[str] = Header(
        default=None,
        alias="X-Community-Admin-Token"
    )
):
    _require_community_admin(admin_token)
    connection = get_connection()
    try:
        drives = connection.execute(
            """
            SELECT id, name, location, starts_on, ends_on, organiser_name,
                   organiser_type, created_at
            FROM community_drives
            WHERE status = 'Proposed' AND is_demo = 0
            ORDER BY id
            """
        ).fetchall()
        contributions = connection.execute(
            """
            SELECT id, drive_id, category, quantity, unit, created_at
            FROM community_contributions
            WHERE status = 'User-reported'
            ORDER BY id
            """
        ).fetchall()
        milestones = connection.execute(
            """
            SELECT id, title, metric_name, metric_value, metric_unit,
                   evidence_note, created_at
            FROM community_milestones
            WHERE status = 'Proposed'
            ORDER BY id
            """
        ).fetchall()
        report_aggregation = (
            "STRING_AGG(r.reason, ', ')"
            if connection.is_postgres
            else "GROUP_CONCAT(r.reason, ', ')"
        )
        knowledge = connection.execute(
            f"""
            SELECT p.id, p.category, p.title, p.content, p.created_at,
                   {report_aggregation} AS report_reasons
            FROM community_knowledge_posts AS p
            LEFT JOIN community_knowledge_reports AS r ON r.post_id = p.id
            WHERE p.moderation_status = 'Reported'
            GROUP BY p.id
            ORDER BY p.id
            """
        ).fetchall()
        return {
            "proposed_drives": [dict(row) for row in drives],
            "reported_contributions": [dict(row) for row in contributions],
            "proposed_milestones": [dict(row) for row in milestones],
            "reported_knowledge": [dict(row) for row in knowledge]
        }
    finally:
        connection.close()


def _drive_schedule_state(starts_on, ends_on):
    today = date.today().isoformat()
    if ends_on < today:
        return "Past"
    if starts_on > today:
        return "Upcoming"
    return "Ongoing"


@app.get("/community/drives")
def get_community_drives(participant_id: Optional[UUID] = None):
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT d.*,
                (
                    SELECT COUNT(*)
                    FROM community_drive_interests AS i
                    WHERE i.drive_id = d.id
                ) AS participation_count,
                CASE WHEN CAST(? AS TEXT) IS NOT NULL AND EXISTS (
                    SELECT 1
                    FROM community_drive_interests AS i
                    WHERE i.drive_id = d.id AND i.participant_id = ?
                ) THEN 1 ELSE 0 END AS registered,
                (
                    SELECT created_at
                    FROM community_drive_status_events AS e
                    WHERE e.drive_id = d.id AND e.to_status = 'Verified'
                    ORDER BY e.id DESC LIMIT 1
                ) AS verified_at,
                (
                    SELECT created_at
                    FROM community_drive_status_events AS e
                    WHERE e.drive_id = d.id AND e.to_status = 'Completed'
                    ORDER BY e.id DESC LIMIT 1
                ) AS completed_at
            FROM community_drives AS d
            ORDER BY d.starts_on ASC, d.id DESC
            """,
            (
                str(participant_id) if participant_id else None,
                str(participant_id) if participant_id else None
            )
        ).fetchall()
        drives = []
        for row in rows:
            is_demo = bool(row["is_demo"])
            drives.append({
                "id": row["id"],
                "name": row["name"],
                "location": row["location"],
                "starts_on": row["starts_on"],
                "ends_on": row["ends_on"],
                "accepted_categories": json.loads(row["accepted_categories"]),
                "accepted_category_labels": [
                    _COMMUNITY_CATEGORY_LABELS[category]
                    for category in json.loads(row["accepted_categories"])
                ],
                "organiser_name": row["organiser_name"],
                "organiser_type": row["organiser_type"],
                "status": row["status"],
                "is_demo": is_demo,
                "source_label": (
                    "Demo data — not a real drive"
                    if is_demo
                    else "Community-submitted drive"
                ),
                "schedule_state": _drive_schedule_state(
                    row["starts_on"],
                    row["ends_on"]
                ),
                "participation_count": row["participation_count"],
                "registered": bool(row["registered"]),
                "verification_recorded": row["verified_at"] is not None,
                "verified_at": row["verified_at"],
                "completion_recorded": row["completed_at"] is not None,
                "completed_at": row["completed_at"],
                "created_at": row["created_at"]
            })
        return {
            "drives": drives,
            "message": (
                f"{len(drives)} community drive proposal(s) found."
                if drives
                else "No community drive proposals are available yet."
            )
        }
    finally:
        connection.close()


@app.post("/community/drives")
def propose_community_drive(request: CommunityDriveProposal):
    name = request.name.strip()
    location = request.location.strip()
    organiser_name = request.organiser_name.strip()
    categories = list(dict.fromkeys(request.accepted_categories))
    if not name or not location or not organiser_name or not categories:
        raise HTTPException(
            status_code=400,
            detail="Drive name, location, organiser and accepted items are required."
        )
    ends_on = request.ends_on or request.starts_on
    if request.starts_on < date.today():
        raise HTTPException(
            status_code=400,
            detail="A proposed drive date cannot be in the past."
        )
    if ends_on < request.starts_on:
        raise HTTPException(
            status_code=400,
            detail="The drive end date cannot be earlier than its start date."
        )

    connection = get_connection()
    try:
        drive_id = insert_returning_id(connection,
            """
            INSERT INTO community_drives
                (name, location, starts_on, ends_on, accepted_categories,
                 organiser_name, organiser_type, status, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Proposed', 0)
            """,
            (
                name,
                location,
                request.starts_on.isoformat(),
                ends_on.isoformat(),
                json.dumps(categories),
                organiser_name,
                request.organiser_type
            )
        )
        connection.commit()
        return {
            "drive_id": drive_id,
            "status": "Proposed",
            "message": (
                "Drive proposal submitted. It is not verified or confirmed."
            )
        }
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not submit community drive proposal: {str(error)}"
        )
    finally:
        connection.close()


@app.post("/community/drives/{drive_id}/interest")
def register_drive_interest(
    drive_id: int,
    request: CommunityDriveInterest
):
    connection = get_connection()
    try:
        drive = connection.execute(
            "SELECT status, is_demo, ends_on FROM community_drives WHERE id = ?",
            (drive_id,)
        ).fetchone()
        if drive is None:
            raise HTTPException(status_code=404, detail="Community drive not found.")
        if drive["is_demo"]:
            raise HTTPException(
                status_code=409,
                detail="Interest cannot be registered for demo data."
            )
        if (
            drive["status"] == "Completed"
            or drive["ends_on"] < date.today().isoformat()
        ):
            raise HTTPException(
                status_code=409,
                detail="Interest registration is closed for this drive."
            )
        try:
            connection.execute(
                """
                INSERT INTO community_drive_interests (drive_id, participant_id)
                VALUES (?, ?)
                """,
                (drive_id, str(request.participant_id))
            )
        except DatabaseIntegrityError:
            raise HTTPException(
                status_code=409,
                detail="This browser has already registered interest in the drive."
            )
        connection.commit()
        count = connection.execute(
            "SELECT COUNT(*) AS count FROM community_drive_interests WHERE drive_id = ?",
            (drive_id,)
        ).fetchone()["count"]
        return {
            "drive_id": drive_id,
            "participation_count": count,
            "message": "Interest registered (user-reported)."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not register drive interest: {str(error)}"
        )
    finally:
        connection.close()


@app.put("/community/drives/{drive_id}/status")
def update_community_drive_status(
    drive_id: int,
    request: CommunityDriveStatusUpdate,
    admin_token: Optional[str] = Header(
        default=None,
        alias="X-Community-Admin-Token"
    )
):
    _require_community_admin(admin_token)
    connection = get_connection()
    try:
        connection.begin_write_transaction()
        drive = connection.execute_for_update(
            "SELECT status, is_demo, ends_on FROM community_drives WHERE id = ?",
            (drive_id,)
        ).fetchone()
        if drive is None:
            raise HTTPException(status_code=404, detail="Community drive not found.")
        if drive["is_demo"]:
            raise HTTPException(
                status_code=409,
                detail="Demo drives cannot be verified or completed."
            )
        if (
            request.status == "Completed"
            and drive["ends_on"] > date.today().isoformat()
        ):
            raise HTTPException(
                status_code=409,
                detail="A future drive cannot be marked completed."
            )
        expected_from_status = {
            "Verified": "Proposed",
            "Completed": "Verified"
        }[request.status]
        if drive["status"] != expected_from_status:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"A drive must be {expected_from_status} before it can be "
                    f"marked {request.status}."
                )
            )
        connection.execute(
            """
            INSERT INTO community_drive_status_events
                (drive_id, from_status, to_status, changed_by, evidence)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                drive_id,
                drive["status"],
                request.status,
                request.admin_name.strip(),
                request.evidence.strip()
            )
        )
        connection.execute(
            "UPDATE community_drives SET status = ? WHERE id = ?",
            (request.status, drive_id)
        )
        connection.commit()
        return {
            "drive_id": drive_id,
            "status": request.status,
            "evidence_recorded": True,
            "message": f"Drive marked {request.status} with an audit record."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not update community drive status: {str(error)}"
        )
    finally:
        connection.close()


@app.post("/community/contributions")
def report_community_contribution(request: CommunityContributionRequest):
    if (
        request.unit == "items"
        and request.quantity != request.quantity.to_integral_value()
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Item quantity must be a positive whole number; received "
                f"{request.quantity}. Decimals are not accepted."
            )
        )
    connection = get_connection()
    try:
        if request.drive_id is not None:
            drive = connection.execute(
                "SELECT id, is_demo FROM community_drives WHERE id = ?",
                (request.drive_id,)
            ).fetchone()
            if drive is None:
                raise HTTPException(status_code=404, detail="Community drive not found.")
            if drive["is_demo"]:
                raise HTTPException(
                    status_code=409,
                    detail="A contribution cannot be linked to demo drive data."
                )
        contribution_id = insert_returning_id(connection,
            """
            INSERT INTO community_contributions
                (participant_id, drive_id, category, quantity, unit)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(request.participant_id),
                request.drive_id,
                request.category,
                float(request.quantity),
                request.unit
            )
        )
        connection.commit()
        return {
            "contribution_id": contribution_id,
            "status": "User-reported",
            "message": (
                "Contribution recorded as user-reported; it has not been "
                "independently verified."
            )
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not record community contribution: {str(error)}"
        )
    finally:
        connection.close()


def _display_community_quantity(value):
    quantity = Decimal(str(value))
    if quantity == quantity.to_integral_value():
        return int(quantity)
    return float(quantity)


@app.get("/community/contributions")
def get_community_contributions(participant_id: Optional[UUID] = None):
    connection = get_connection()
    try:
        totals = connection.execute(
            """
            SELECT status, unit, COUNT(*) AS report_count,
                   COALESCE(SUM(quantity), 0) AS quantity
            FROM community_contributions
            GROUP BY status, unit
            """
        ).fetchall()
        summary = {
            "User-reported": {"items": 0, "kg": 0, "reports": 0},
            "Verified": {"items": 0, "kg": 0, "reports": 0}
        }
        for row in totals:
            summary[row["status"]][row["unit"]] = _display_community_quantity(
                row["quantity"]
            )
            summary[row["status"]]["reports"] += row["report_count"]

        my_contributions = []
        participation_count = 0
        if participant_id:
            rows = connection.execute(
                """
                SELECT id, drive_id, category, quantity, unit, status, created_at
                FROM community_contributions
                WHERE participant_id = ?
                ORDER BY id DESC
                """,
                (str(participant_id),)
            ).fetchall()
            my_contributions = []
            for row in rows:
                contribution = dict(row)
                contribution["quantity"] = _display_community_quantity(
                    contribution["quantity"]
                )
                my_contributions.append(contribution)
            participation_count = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM community_drive_interests
                WHERE participant_id = ?
                """,
                (str(participant_id),)
            ).fetchone()["count"]
        return {
            "summary": summary,
            "my_contributions": my_contributions,
            "my_drive_registrations": participation_count,
            "message": (
                "Only entries explicitly marked Verified have an administrator "
                "evidence record; all other figures are user-reported."
            )
        }
    finally:
        connection.close()


@app.put("/community/contributions/{contribution_id}/verify")
def verify_community_contribution(
    contribution_id: int,
    request: CommunityContributionVerification,
    admin_token: Optional[str] = Header(
        default=None,
        alias="X-Community-Admin-Token"
    )
):
    _require_community_admin(admin_token)
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT status FROM community_contributions WHERE id = ?",
            (contribution_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Contribution not found.")
        if row["status"] != "User-reported":
            raise HTTPException(
                status_code=409,
                detail="Only user-reported contributions can be verified."
            )
        timestamp_expression = current_timestamp_expression(connection)
        connection.execute(
            """
            UPDATE community_contributions
            SET status = 'Verified', verification_evidence = ?,
                verified_by = ?, verified_at = {timestamp_expression}
            WHERE id = ?
            """.format(timestamp_expression=timestamp_expression),
            (
                request.evidence.strip(),
                request.admin_name.strip(),
                contribution_id
            )
        )
        connection.commit()
        return {
            "contribution_id": contribution_id,
            "status": "Verified",
            "evidence_recorded": True,
            "message": "Contribution verified with an audit record."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not verify community contribution: {str(error)}"
        )
    finally:
        connection.close()


@app.post("/community/milestones")
def propose_community_milestone(request: CommunityMilestoneProposal):
    if (
        request.metric_unit in ("items", "drives", "participants")
        and not request.metric_value.is_integer()
    ):
        raise HTTPException(
            status_code=400,
            detail="Item, drive and participant milestone values must be whole numbers."
        )
    connection = get_connection()
    try:
        milestone_id = insert_returning_id(connection,
            """
            INSERT INTO community_milestones
                (title, metric_name, metric_value, metric_unit, evidence_note,
                 proposed_by, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Proposed')
            """,
            (
                request.title.strip(),
                request.metric_name.strip(),
                request.metric_value,
                request.metric_unit,
                request.evidence_note.strip(),
                str(request.participant_id)
            )
        )
        connection.commit()
        return {
            "milestone_id": milestone_id,
            "status": "Proposed",
            "message": (
                "Milestone submitted as user-reported; it is not independently verified."
            )
        }
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not submit community milestone: {str(error)}"
        )
    finally:
        connection.close()


@app.get("/community/milestones")
def get_community_milestones():
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT id, title, metric_name, metric_value, metric_unit, status,
                   evidence_note, verification_evidence, verified_at, created_at
            FROM community_milestones
            ORDER BY id DESC
            """
        ).fetchall()
        return {
            "milestones": [
                {
                    "id": row["id"],
                    "title": row["title"],
                    "metric_name": row["metric_name"],
                    "metric_value": row["metric_value"],
                    "metric_unit": row["metric_unit"],
                    "status": row["status"],
                    "evidence_recorded": bool(row["evidence_note"]),
                    "verification_evidence_recorded": bool(
                        row["verification_evidence"]
                    ),
                    "verified_at": row["verified_at"],
                    "created_at": row["created_at"]
                }
                for row in rows
            ],
            "message": (
                "Milestone values remain proposals until verified with evidence."
            )
        }
    finally:
        connection.close()


@app.put("/community/milestones/{milestone_id}/verify")
def verify_community_milestone(
    milestone_id: int,
    request: CommunityMilestoneVerification,
    admin_token: Optional[str] = Header(
        default=None,
        alias="X-Community-Admin-Token"
    )
):
    _require_community_admin(admin_token)
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT status FROM community_milestones WHERE id = ?",
            (milestone_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Milestone not found.")
        if row["status"] != "Proposed":
            raise HTTPException(
                status_code=409,
                detail="Only proposed milestones can be verified."
            )
        timestamp_expression = current_timestamp_expression(connection)
        connection.execute(
            """
            UPDATE community_milestones
            SET status = 'Verified', verification_evidence = ?,
                verified_by = ?, verified_at = {timestamp_expression}
            WHERE id = ?
            """.format(timestamp_expression=timestamp_expression),
            (
                request.evidence.strip(),
                request.admin_name.strip(),
                milestone_id
            )
        )
        connection.commit()
        return {
            "milestone_id": milestone_id,
            "status": "Verified",
            "evidence_recorded": True,
            "message": "Milestone verified with an evidence record."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not verify community milestone: {str(error)}"
        )
    finally:
        connection.close()


@app.get("/community/knowledge")
def get_community_knowledge():
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT p.id, p.category, p.title, p.content, p.created_at,
                (
                    SELECT COUNT(*)
                    FROM community_knowledge_reports AS r
                    WHERE r.post_id = p.id
                ) AS report_count
            FROM community_knowledge_posts AS p
            WHERE p.moderation_status = 'Published'
            ORDER BY p.id DESC
            """
        ).fetchall()
        return {
            "posts": [
                {
                    "id": row["id"],
                    "category": row["category"],
                    "title": row["title"],
                    "content": row["content"],
                    "report_count": row["report_count"],
                    "trust_label": "Community-shared / Unverified",
                    "created_at": row["created_at"]
                }
                for row in rows
            ],
            "message": (
                f"{len(rows)} community knowledge contribution(s) available."
                if rows
                else "No community knowledge contributions have been shared yet."
            )
        }
    finally:
        connection.close()


@app.post("/community/knowledge")
def create_community_knowledge_post(
    request: CommunityKnowledgePostRequest
):
    title = request.title.strip()
    content = request.content.strip()
    if not title or not content:
        raise HTTPException(
            status_code=400,
            detail="A title and practical knowledge contribution are required."
        )
    connection = get_connection()
    try:
        post_id = insert_returning_id(connection,
            """
            INSERT INTO community_knowledge_posts
                (participant_id, category, title, content)
            VALUES (?, ?, ?, ?)
            """,
            (
                str(request.participant_id),
                request.category,
                title,
                content
            )
        )
        connection.commit()
        return {
            "post_id": post_id,
            "moderation_status": "Published",
            "trust_label": "Community-shared / Unverified",
            "message": (
                "Contribution shared. Do not include contact details, passwords "
                "or unverified hazardous repair instructions."
            )
        }
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not share community knowledge: {str(error)}"
        )
    finally:
        connection.close()


@app.post("/community/knowledge/{post_id}/report")
def report_community_knowledge(
    post_id: int,
    request: CommunityKnowledgeReportRequest
):
    connection = get_connection()
    try:
        post = connection.execute(
            "SELECT moderation_status FROM community_knowledge_posts WHERE id = ?",
            (post_id,)
        ).fetchone()
        if post is None:
            raise HTTPException(status_code=404, detail="Knowledge post not found.")
        if post["moderation_status"] == "Hidden":
            raise HTTPException(status_code=404, detail="Knowledge post not found.")
        try:
            connection.execute(
                """
                INSERT INTO community_knowledge_reports
                    (post_id, reporter_id, reason)
                VALUES (?, ?, ?)
                """,
                (post_id, str(request.reporter_id), request.reason)
            )
        except DatabaseIntegrityError:
            raise HTTPException(
                status_code=409,
                detail="This browser has already reported this contribution."
            )
        connection.execute(
            """
            UPDATE community_knowledge_posts
            SET moderation_status = 'Reported'
            WHERE id = ?
            """,
            (post_id,)
        )
        connection.commit()
        return {
            "post_id": post_id,
            "moderation_status": "Reported",
            "message": "Contribution hidden pending moderator review."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not report community knowledge: {str(error)}"
        )
    finally:
        connection.close()


@app.put("/community/knowledge/{post_id}/moderation")
def moderate_community_knowledge(
    post_id: int,
    request: CommunityKnowledgeModeration,
    admin_token: Optional[str] = Header(
        default=None,
        alias="X-Community-Admin-Token"
    )
):
    _require_community_admin(admin_token)
    connection = get_connection()
    try:
        timestamp_expression = current_timestamp_expression(connection)
        cursor = connection.execute(
            """
            UPDATE community_knowledge_posts
            SET moderation_status = ?, moderated_by = ?,
                moderation_note = ?, moderated_at = {timestamp_expression}
            WHERE id = ?
            """.format(timestamp_expression=timestamp_expression),
            (
                request.status,
                request.admin_name.strip(),
                request.note.strip(),
                post_id
            )
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Knowledge post not found.")
        connection.commit()
        return {
            "post_id": post_id,
            "moderation_status": request.status,
            "message": "Community contribution moderation action recorded."
        }
    except HTTPException:
        connection.rollback()
        raise
    except Exception as error:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not moderate community knowledge: {str(error)}"
        )
    finally:
        connection.close()