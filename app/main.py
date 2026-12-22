import os
import base64
import logging
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
from supabase import create_client, Client
import resend

from app.logic.diagnostico import compute_assessment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("qualitytrace")

# ---------------------------------------------------------------------------
# Config — everything comes from environment variables (never hardcode keys)
# ---------------------------------------------------------------------------
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]
RESEND_API_KEY = os.environ["RESEND_API_KEY"]
FROM_EMAIL = os.environ.get("FROM_EMAIL", "reports@qualitytrace.au")
ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS", "https://joseportal.github.io"
).split(",")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
resend.api_key = RESEND_API_KEY

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")
jinja_env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

app = FastAPI(title="QualityTrace — Self-Assessment API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["POST"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Input model
# ---------------------------------------------------------------------------
class AssessmentRequest(BaseModel):
    email: EmailStr
    certified: str  # "yes" | "no"
    predio: str | None = None  # farm/property name
    answers: dict[str, str]  # e.g. {"traceability_0": "yes", ...}


# ---------------------------------------------------------------------------
# Main endpoint
# ---------------------------------------------------------------------------
@app.post("/diagnostico")
def create_assessment(payload: AssessmentRequest):
    email = payload.email.lower().strip()

    # 1. One free report per email — checked in Supabase, not in the browser
    existing = (
        supabase.table("reports")
        .select("id")
        .eq("email", email)
        .execute()
    )
    if existing.data:
        raise HTTPException(
            status_code=409,
            detail="You've already generated your free report with this email.",
        )

    # 2. Recompute the result server-side (source of truth)
    resultado = compute_assessment(payload.answers)

    # 3. Generate the PDF with WeasyPrint from the Jinja2 template
    template = jinja_env.get_template("reporte.html")
    html_str = template.render(
        fecha=datetime.now(timezone.utc).strftime("%d %B %Y"),
        predio=payload.predio,
        resultado=resultado,
    )
    pdf_bytes = HTML(string=html_str, base_url=TEMPLATES_DIR).write_pdf()

    # 4. Send the email with the PDF attached via Resend
    pdf_b64 = base64.b64encode(pdf_bytes).decode()
    try:
        resend.Emails.send(
            {
                "from": FROM_EMAIL,
                "to": [email],
                "subject": "Your self-assessment report — QualityTrace",
                "html": (
                    "<p>Hi,</p>"
                    "<p>Attached is your Freshcare FSQ4.2 compliance self-assessment report.</p>"
                    "<p>If you'd like to talk about closing these gaps before your next audit, "
                    "just reply to this email or reach us at "
                    "qualitytrace.au@gmail.com.</p>"
                ),
                "attachments": [
                    {
                        "filename": "self-assessment-report.pdf",
                        "content": pdf_b64,
                    }
                ],
            }
        )
    except Exception:
        logger.exception("Failed to send email via Resend")
        raise HTTPException(
            status_code=502, detail="Couldn't send the email. Please try again."
        )

    # 5. Log the lead — only after a successful send
    supabase.table("reports").insert(
        {
            "email": email,
            "certified": payload.certified,
            "predio": payload.predio,
            "overall_pct": resultado["overall_pct"],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    ).execute()

    return {"success": True, "overall_pct": resultado["overall_pct"]}


@app.get("/health")
def health():
    # Render pone el commit desplegado en RENDER_GIT_COMMIT. Así se puede
    # comprobar desde fuera qué versión de main está corriendo.
    return {"status": "ok", "version": os.environ.get("RENDER_GIT_COMMIT", "desconocida")}
