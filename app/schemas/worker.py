from pydantic import BaseModel, Field
from app.schemas.adhaar import AADHAAR_SCHEMA
from app.schemas.bank_acc import BANK_PASSBOOK_SCHEMA
from app.schemas.esic_ip import ESIC_SCHEMA
from app.schemas.uan_pf import PF_UAN_SCHEMA
from app.schemas.offer_letter import OFFER_LETTER_SCHEMA

class WorkerDetails(BaseModel):
    document_type: str = Field(description="Type of document")
    name: str | None = None
    father_name: str | None = None
    date_of_birth: str | None = None
    uan: str | None = None
    esic_number: str | None = None
    bank_account_number: str | None = None
    ifsc: str | None = None
    identity_number_last4: str | None = None
    driving_licence_number: str | None = None

DOCUMENT_KEYWORDS = {
    "aadhaar": ["aadhaar", "aadhar", "uidai","adhar"],
    "bank_passbook": ["bank", "passbook", "bank_statement"],
    "esic": ["esic", "esi", "insurance"],
    "pf_uan": ["uan", "pf", "epfo", "provident_fund"],
    "offer_letter": ["offer_letter", "offer", "appointment_letter","off"],
}

DOCUMENT_ALL_SCHEMAS = {
    "aadhaar": AADHAAR_SCHEMA,
    "bank_passbook": BANK_PASSBOOK_SCHEMA,
    "esic": ESIC_SCHEMA,
    "pf_uan": PF_UAN_SCHEMA,
    "offer_letter": OFFER_LETTER_SCHEMA,
}


MAPPED_MANTRA_FIELDS = {
    # 1. Personal Information
    "name": {
        "PF/UAN": "name",
        "Aadhaar": "name",
        "Bank Passbook": "account_holder_name",
        "ESIC": "name_of_ip",
        "Offer Letter": "name_of_employee",
    },

    "father_name": {
        "PF/UAN": "father_or_husband_name",
        "Aadhaar": "father_name",
        "ESIC": "father_or_husband_name",
        "Offer Letter": "father_name",
    },

    "date_of_birth": {
        "Aadhaar": "date_of_birth",
        "ESIC": "date_of_birth",
        "Offer Letter": "date_of_birth",
    },

    "gender": {
        "PF/UAN": "gender",
        "ESIC": "gender",
        "Aadhaar": "gender",
    },

    "marital_status": {
        "ESIC": "marital_status",
    },

    "mobile_number": {
        "ESIC": "mobile_number",
    },

    # 2. Employment Information
    "date_of_joining": {
        "PF/UAN": "date_of_joining",
        "ESIC": "date_of_appointment",
        "Offer Letter": "date_of_joining",
    },

    "name_of_employer": {
        "ESIC": "name_of_employer",
    },

    "designation": {
        "Offer Letter": "designation",
    },

    "skill_category": {
        "Offer Letter": "skill_category",
    },

    "amount": {
        "Offer Letter": "fixed_gross",
    },

    # 3. PF / ESIC / Identity Information
    "uan_number": {
        "PF/UAN": "uan_number",
        "Offer Letter": "uan_number",
    },

    "member_id": {
        "PF/UAN": "member_id",
    },

    "esic_number": {
        "ESIC": "insurance_number",
        "Offer Letter": "esic_number",
    },

    "aadhaar_number": {
        "Aadhaar": "aadhaar_number",
        "Offer Letter": "aadhaar_number",
    },

    # 4. Bank Information
    "bank_name": {
        "Bank Passbook": "bank_name",
    },

    "account_number": {
        "Bank Passbook": "account_number",
    },

    "ifsc_code": {
        "Bank Passbook": "ifsc_code",
    },

    # 5. Nominee Information
    "name_of_nominee": {
        "ESIC": "name_of_nominee",
    },

    "relation_with_ip": {
        "ESIC": "relation_with_ip",
    },

    # 6. Present Address - ESIC
    "present_full_address": {
        "ESIC": "present_full_address",
    },

    "present_country": {
        "ESIC": "present_country",
    },

    "present_state": {
        "ESIC": "present_state",
    },

    "present_district": {
        "ESIC": "present_district",
    },
    "present_village": {
        "ESIC": "present_village",
    },

    "present_tehsil": {
        "ESIC": "present_tehsil",
    },

    "present_post": {
        "ESIC": "present_post",
    },

    "present_pincode": {
        "ESIC": "present_pincode",
    },

    # 7. Permanent Address - Aadhaar
    "permanent_full_address": {
        "Aadhaar": "permanent_full_address",
    },

    "permanent_country": {
        "Aadhaar": "permanent_country",
    },

    "permanent_state": {
        "Aadhaar": "permanent_state",
    },

    "permanent_district": {
        "Aadhaar": "permanent_district",
    },
    "permanent_village": {
        "Aadhaar": "permanent_village",
    },

    "permanent_tehsil": {
        "Aadhaar": "permanent_tehsil",
    },

    "permanent_post": {
        "Aadhaar": "permanent_post",
    },

    "permanent_pincode": {
        "Aadhaar": "permanent_pincode",
    },
}

# =====================================================
# 1. SKILL CATEGORY - MINIMUM DAILY WAGE
# =====================================================
SKILL_WAGE_RULES = {
    "unskilled": "478",
    "semi skilled": '530',
    "semiskilled": '530',
    "skilled": "568",
    "high skilled": "630",
    "highly skilled": "630",
}
# =====================================================
# 1. SKILL CATEGORY - EXPERINCE
# =====================================================
EXPERIENCE={
  "Unskilled": {
    "Experience Years": "0",
    "Experience Months": "0"
  },
  "Semi-Skilled": {
    "Experience Years": "1",
    "Experience Months": "0"
  },
  "Skilled": {
    "Experience Years": '2',
    "Experience Months": "0"
  },
  "Highly Skilled": {
    "Experience Years": "3",
    "Experience Months": '0'
  }
}


# =====================================================
# 1. MANTRA DEFAULTS FIELD
# =====================================================
MANTRA_DEFAULTS = {

    # User Input Values
    "plant": "Iron",
    "princple_employer":"jindal Steel odisha",
    "work_order":"38878528",
    "height_pass_required": "No",
    "living_stay": "rented",
    "religion":"hindu",
    "caste":"obc",
    "number_of_children":"1",
    "experience_years": "0",
    "experience_months": "0",
    "emergency_contact_number":"8511283107",
#add qualification and and his/her division and maried and single,

    #fixed values
    "qualification":"",
    "qualification_grade":"",
    "old_gate_pass_id":"",
    "family_planning": "No",
    "blood_group":"A+",
    "wage_type": "Monthly",
    "wage_special_allowance":"0",
    "entity_type":"Worker",
    "manpower_type": "Approved Manpower",
    "police_verification": "No",
    "mobile_allowed": "No",
    "pf_applicability": "Yes",
    "esic_applicability": "Yes",
    "nationality": "Indian",
    "shift":"shift G",
    "land_type":"other",
    "covid19_vaccine": "covaxin",
    "week_off":"Sunday",
    "present_country": "India",
    "permanent_country": "India",
}


# =====================================================
# 2. MANTRA FIELD LABEL MAPPING
# =====================================================

MANTRA_FIELD_MAPPING = {

    # Worker details
    "aadhaar_number":"Adhaar Number",
    "first_name": "First Name",
    "middle_name": "Middle Name",
    "last_name": "Last Name",
    "mobile_number": "Contact Number",
    "gender": "Gender",
    "date_of_birth": "Date Of Birth",
    "date_of_joining": "Date Of Joining",
    "old_gate_pass_id": "Old Gate-Pass Id",
    "father_name": "Father Name",
    "marital_status": "Marital Status",

    # Employment details
    "name_of_employer": "Name Of Employer",
    "princple_employer":"Princple employer",
    "plant": "Plant",
    "entity_type": "Entity Type",
    "designation": "Designation",
    "shift": "Shift",
    "work_order": "Work Order",
    "manpower_type": "Manpower Type",
    "height_pass_required": "Height Pass Required",
    "wage_type": "Wage Type",
    "amount": "Amount",
    "minimum_wages_per_day": "Minimum Wages Per Day",
    "wage_special_allowance": "Wage Special Allowance",
    "week_off": "Week Off",
    "skill_category": "Skill Category",

    # PF / ESIC
    "pf_type": "PF Type",
    "pf_applicability": "PF Applicability",
    "member_id": "PF Member ID",
    "uan_number": "UAN",
    "insurance_type": "Insurance Type",
    "esic_applicability": "ESIC Applicability",
    "esic_number": "ESIC Number",

    # Personal details
    "blood_group": "Blood Group",
    "emergency_contact_number": "Emergency Contact Number",
    "nationality": "Nationality",
    "qualification": "Qualification",
    "qualification_grade": "Qualification Grade",
    "name_of_nominee": "Nominee Name",
    "relation_with_ip": "Nominee Relation",
    "religion": "Religion",
    "caste": "Caste",

    # Other details
    "experience_years": "Experience Years",
    "experience_months": "Experience Months",
    "living_stay": "Living Stay",
    "family_planning": "Family Planning",
    "number_of_children": "Number Of Children",
    "police_verification": "Police Verification",
    "mobile_allowed": "Mobile Allowed",
    "land_type": "Land Type",
    "covid19_vaccine": "Covid19 Vaccine",

    # Bank details
    "bank_name": "Bank Name",
    "account_number": "Bank Account Number",
    "ifsc_code": "IFSC Code",

    # Present address
    "present_country": "Present Country",
    "present_state": "Present State",
    "present_district": "Present District",
    "present_full_address": "Present Address",
    "present_village": "Present Village",
    "present_tehsil": "Present Tehsil",
    "present_post": "Present Post",
    "present_pincode": "Present Pincode",

    # Permanent address
    "permanent_country": "Permanent Country",
    "permanent_state": "Permanent State",
    "permanent_district": "Permanent District",
    "permanent_full_address": "Permanent Address",
    "permanent_village": "Permanent Village",
    "permanent_tehsil": "Permanent Tehsil",
    "permanent_post": "Permanent Post",
    "permanent_pincode": "Permanent Pincode",
}