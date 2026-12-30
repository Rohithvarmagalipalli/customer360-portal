from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=200)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("company_name", "first_name", "last_name", "phone", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class RegisterResponse(BaseModel):
    customer_id: UUID
    user_id: UUID
    email: EmailStr
    status: str
    message: str


class LoginStartRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_login_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class LoginStartResponse(BaseModel):
    message: str
    otp_expires_in_seconds: int


class LoginVerifyRequest(BaseModel):
    email: EmailStr
    otp_code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")

    @field_validator("email", mode="before")
    @classmethod
    def normalize_verify_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class LoginVerifyResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID
    customer_id: UUID
    email: EmailStr
    role: str
    status: str


class CurrentUserResponse(BaseModel):
    user_id: UUID
    customer_id: UUID
    company_name: str
    first_name: str
    last_name: str
    display_name: str | None
    email: EmailStr
    phone: str | None
    role: str
    status: str


class ProviderResponse(BaseModel):
    provider_id: UUID
    full_name: str
    specialty: str
    clinic_name: str
    city: str
    state: str
    rating: float
    accepting_new_patients: bool


class AvailabilityResponse(BaseModel):
    availability_id: UUID
    provider_id: UUID
    starts_at: datetime
    ends_at: datetime
    status: str


class AppointmentBookRequest(BaseModel):
    availability_id: UUID
    visit_type: str = Field(default="IN_PERSON", pattern=r"^(IN_PERSON|VIDEO|PHONE)$")
    reason_category: str = Field(default="GENERAL", min_length=1, max_length=80)


class AppointmentResponse(BaseModel):
    appointment_id: UUID
    provider_id: UUID
    provider_name: str
    specialty: str
    clinic_name: str
    city: str
    state: str
    starts_at: datetime
    ends_at: datetime
    visit_type: str
    reason_category: str
    status: str
    confirmation_email_sent_at: datetime | None
