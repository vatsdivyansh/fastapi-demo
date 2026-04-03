from pydantic import BaseModel, EmailStr, AnyUrl, Field, field_validator , computed_fieldvalidate_email , model_validator
from typing import Optional

class Patient(BaseModel):
    name: str = Field(max_length=50, title='Name of the patient', examples=['Nitish', 'Amit'])
    email: EmailStr
    linkedIn_url: AnyUrl                          
    age: int = Field(gt=0, lt=100)                
    weight: float = Field(gt=0, strict=True)
    married: Optional[bool] = Field(default=None, description='Is the patient married or not')
    allergies: Optional[list[str]] = None         
    contact_details: dict[str, str]

    @computed_field
    @property
    def bmi(patient: Patient):
        bmi = round(self.weight/(self.height**2),2)
        return bmi 
    @model_validator(mode = 'after')
    def validate_emergency_contact(cls,model):
        if model.age >60 and 'emergency' not in model.contact_details:
            raise ValueError("Patients older than 60 must have an emergency contact ")
    @field_validator('email')
    @classmethod
    def email_validator(cls, value):
        valid_domains = ['hdfc.com', 'icici.com']
        domain = value.split('@')[1]
        if domain not in valid_domains:
            raise ValueError('Not a valid domain')
        return value

    @field_validator('name')
    @classmethod
    def transform_name(cls, value):
        return value.upper()
    

    