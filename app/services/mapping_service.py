
from app.schemas.worker import MANTRA_FIELD_MAPPING,MANTRA_DEFAULTS,SKILL_WAGE_RULES,EXPERIENCE
from typing import Any

# =====================================================
# 3. APPLY DEFAULT VALUES
# =====================================================

def apply_mantra_defaults(worker_profile: dict) -> dict:

    data = worker_profile.copy()

    for field, default_value in MANTRA_DEFAULTS.items():

        # Existing profile value always has priority.
        if data.get(field) is None or data.get(field) == "":
            data[field] = default_value

    return data


# =====================================================
# 4. SPLIT FULL NAME
# =====================================================

def split_full_name(full_name: str) -> dict:

    if not full_name:
        return {
            "first_name": None,
            "middle_name": "",
            "last_name": "",
        }

    parts = full_name.strip().split()

    if len(parts) == 1:
        return {
            "first_name": parts[0],
            "middle_name": "",
            "last_name": "",
        }

    if len(parts) == 2:
        return {
            "first_name": parts[0],
            "middle_name": "",
            "last_name": parts[1],
        }

    return {
        "first_name": parts[0],
        "middle_name": " ".join(parts[1:-1]),
        "last_name": parts[-1],
    }


# =====================================================
# 5. NORMALIZE YES / NO
# =====================================================

def normalize_yes_no(value: Any):

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, str):

        normalized = value.strip().lower()

        if normalized in ("yes", "y", "true"):
            return "Yes"

        if normalized in ("no", "n", "false"):
            return "No"

    return value


# =====================================================
# 6. GET DAILY WAGE
# =====================================================

def get_daily_wage(skill_category: str):

    if not skill_category:
        return None

    normalized = " ".join(
        skill_category.strip().lower().split()
    )

    return SKILL_WAGE_RULES.get(normalized)

# =====================================================
# 7. GET EXPERIENCE
# =====================================================
def get_experinece(skill_category:str):
    if not skill_category:
        return None
    return EXPERIENCE.get(skill_category)

# =====================================================
# 7. APPLY BUSINESS RULES
# =====================================================

def apply_mantra_rules(worker_profile: dict) -> dict:

    data = worker_profile.copy()

    # ---------------------------------------------
    # Full name splitting
    # ---------------------------------------------

    full_name = data.get("name") or data.get("full_name")

    if full_name:

        split_name = split_full_name(full_name)

        for key, value in split_name.items():

            if not data.get(key):
                data[key] = value

    # ---------------------------------------------
    # Minimum daily wage
    # ---------------------------------------------

    skill_category = data.get("skill_category")

    if skill_category:
        experience=get_experinece(skill_category)
        print(experience)
        data["experience_years"]=experience["Experience Years"]
        data["experience_months"]=experience["Experience Months"]
        daily_wage = get_daily_wage(skill_category)

        if daily_wage is not None:
            data["minimum_wages_per_day"] = daily_wage

    # ---------------------------------------------
    # PF Type based on UAN
    # ---------------------------------------------

    uan_number = data.get("uan_number")

    if uan_number and str(uan_number).strip():
        data["pf_type"] = "PF Avail"

    # ---------------------------------------------
    # Family Planning based on the worker's Marital Status.
    # ---------------------------------------------
    marital_status=data.get("marital_status")
    if marital_status and marital_status.lower() == "married":
        data["family_planning"]="Yes"

    # ---------------------------------------------
    # Insurance type based on gross salary
    # ---------------------------------------------
    gross_salary = data.get("gross_salary")

    if gross_salary is None:
        gross_salary = data.get("amount")

    if gross_salary is not None:

        try:
            gross_salary = float(gross_salary)

            if gross_salary > 21000:
                data["insurance_type"] = "WC"
            else:
                data["insurance_type"] = "ESIC"

        except (TypeError, ValueError):
            pass

    # ---------------------------------------------
    # Normalize Yes / No values
    # ---------------------------------------------

    for field, value in data.items():

        if value is not None:
            normalized = normalize_yes_no(value)

            if normalized in ("Yes", "No"):
                data[field] = normalized

    return data


# =====================================================
# 8. PREPARE FINAL MANTRA DATA
# =====================================================

def prepare_mantra_data(worker_profile: dict) -> dict:

    # Apply defaults first.
    data = apply_mantra_defaults(worker_profile)

    # Apply business rules.
    data = apply_mantra_rules(data)

    # Map common keys to Mantra labels.
    mantra_data = {}
    missing_field_values=[]

    for profile_key, mantra_label in MANTRA_FIELD_MAPPING.items():
        # if profile_key  not in data.keys():
        #     missing_field_values.append({ "field": profile_key,
        #          "type": "text",
        #         "required": True,})
              
        mantra_data[mantra_label] = data.get(profile_key)

        # 
    for labes, values in mantra_data.items():
        if values is None:
            missing_field_values.append({ "field": labes,
                "type": "text",
                "required": True,})
    return {
        "mantra_data":mantra_data,
        "missing_field_values":missing_field_values
        }