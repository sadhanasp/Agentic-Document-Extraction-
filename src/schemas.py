# src/schemas.py
from pydantic import BaseModel, Field, validator, ValidationError
from typing import List, Optional, Literal, Union, Dict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, getcontext
from dateutil import parser as date_parser

# numeric precision
getcontext().prec = 28

# -------------------------
# Low-level building blocks
# -------------------------
class FieldSpan(BaseModel):
    page: int = Field(..., ge=1)
    bbox: List[int] = Field(..., min_items=4, max_items=4,
                            description="[x1,y1,x2,y2] in pixels")

    @validator("bbox")
    def check_bbox(cls, v):
        if any(not isinstance(i, int) for i in v):
            raise ValueError("bbox must contain integers")
        x1, y1, x2, y2 = v
        if x2 <= x1 or y2 <= y1:
            raise ValueError("bbox coordinates invalid (x2>x1, y2>y1 required)")
        return v

class KVField(BaseModel):
    name: str
    value: Optional[str] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    source: Optional[FieldSpan] = None

    @validator("confidence", pre=True, always=True)
    def normalize_confidence(cls, v):
        if v is None:
            return None
        try:
            f = float(v)
            # allow 0..100 or 0..1 scales
            if f > 1:
                f = f / 100.0
            return round(max(0.0, min(1.0, f)), 3)
        except Exception:
            return None

# -------------------------
# Line item & medicine types
# -------------------------
class LineItem(BaseModel):
    description: Optional[str] = None
    qty: Optional[Decimal] = None
    price: Optional[Decimal] = None
    amount: Optional[Decimal] = None

    @validator("qty", pre=True)
    def parse_qty(cls, v):
        if v is None:
            return None
        s = str(v).strip().replace(",", "")
        try:
            d = Decimal(s)
            return d
        except InvalidOperation:
            return None

    @validator("price", "amount", pre=True)
    def parse_money(cls, v):
        if v is None:
            return None
        s = str(v).strip().replace(",", "").replace("₹", "").replace("$", "")
        try:
            d = Decimal(s)
            return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            return None

class Medicine(BaseModel):
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None

# -------------------------
# Document schemas
# -------------------------
class BaseDoc(BaseModel):
    doc_type: str
    fields: List[KVField] = []
    overall_confidence: Optional[float] = None
    qa: Dict = {}
    custom_fields: Dict[str, Optional[str]] = {}  # holds arbitrary UI-requested fields

    @validator("overall_confidence", pre=True, always=True)
    def norm_overall_conf(cls, v):
        if v is None:
            return None
        try:
            f = float(v)
            if f > 1:
                f = f / 100.0
            return round(max(0.0, min(1.0, f)), 3)
        except:
            return None

class InvoiceSchema(BaseDoc):
    doc_type: Literal["invoice"]
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    seller: Optional[str] = None
    buyer: Optional[str] = None
    line_items: List[LineItem] = []
    subtotal: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None

    @validator("invoice_date", pre=True)
    def parse_invoice_date(cls, v):
        if not v:
            return None
        try:
            dt = date_parser.parse(str(v), dayfirst=False)
            return dt.date().isoformat()
        except Exception:
            return None

    @validator("subtotal", "tax", "total", pre=True)
    def parse_amounts(cls, v):
        if v is None:
            return None
        s = str(v).strip().replace(",", "").replace("₹", "").replace("$", "")
        try:
            d = Decimal(s)
            return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            return None

class MedicalBillSchema(BaseDoc):
    doc_type: Literal["medical_bill"]
    hospital_name: Optional[str] = None
    patient_name: Optional[str] = None
    visit_date: Optional[str] = None
    services: List[LineItem] = []
    subtotal: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None

    @validator("visit_date", pre=True)
    def parse_visit_date(cls, v):
        if not v:
            return None
        try:
            dt = date_parser.parse(str(v), dayfirst=False)
            return dt.date().isoformat()
        except:
            return None

    @validator("subtotal", "tax", "total", pre=True)
    def parse_money_fields(cls, v):
        if v is None:
            return None
        s = str(v).strip().replace(",", "").replace("₹", "").replace("$", "")
        try:
            d = Decimal(s)
            return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            return None

class PrescriptionSchema(BaseDoc):
    doc_type: Literal["prescription"]
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    date: Optional[str] = None
    medicines: List[Medicine] = []
    notes: Optional[str] = None
    signature_present: Optional[bool] = None

    @validator("date", pre=True)
    def parse_presc_date(cls, v):
        if not v:
            return None
        try:
            dt = date_parser.parse(str(v), dayfirst=False)
            return dt.date().isoformat()
        except:
            return None

# union type for convenience
DocSchema = Union[InvoiceSchema, MedicalBillSchema, PrescriptionSchema]

# -------------------------
# Helper utilities
# -------------------------
def schema_json_for_prompt(model_cls, indent: int = 2) -> str:
    """
    Return a JSON Schema string suitable to include in an LLM prompt.
    Example: schema_json_for_prompt(InvoiceSchema)
    """
    return model_cls.schema_json(indent=indent)

def parse_extraction_result(obj: dict):
    """
    Accept a raw dict (LLM output) and attempt to parse into proper Pydantic model
    based on obj['doc_type']. Raises ValidationError if invalid.
    """
    doc_type = obj.get("doc_type")
    if doc_type == "invoice":
        return InvoiceSchema.parse_obj(obj)
    if doc_type == "medical_bill":
        return MedicalBillSchema.parse_obj(obj)
    if doc_type == "prescription":
        return PrescriptionSchema.parse_obj(obj)
    raise ValueError("Unknown doc_type when parsing extraction result")
