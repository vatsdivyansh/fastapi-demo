from fastapi import FastAPI , Path , HTTPException ,  Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel , Field , computed_field

from typing import Annotated , Literal ,Optional
import json
app = FastAPI() 
class Patient(BaseModel):
    id: Annotated[str , Field(...,description='ID of the patient' , examples = ['P001'])]
    name: Annotated[str , Field(...,description = 'Name of the Patient' , examples = ['Nitish' , 'Amit'])]
    city: Annotated[str , Field(...,description = 'City of the Patient' , examples = ['Delhi','Mumbai'])] 
    age: Annotated[int,Field(...,description = 'Age of the Patient')]
    gender: Annotated[Literal['male','female','other'] ,Field(...,description= 'Gender of the Patient')]

    height: Annotated[float ,Field(...,gt=0,description='Height of the Patient(in mts)')]
    weight: Annotated[float,Field(...,gt=0,description='Weight of the Patient(in Kgs)')]

    @computed_field
    @property
    def bmi(self)->float:
        bmi = round(self.weight / (self.height**2),2)
        return bmi 

    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        
        else:
            return 'Obese'
class PatientUpdate(BaseModel):
    # id isnt included here coz we will use that as path params
    name : Annotated[Optional[str],Field(default = None)]
    city: Annotated[Optional[str] , Field(defualt = None)]
    age: Annotated[Optional[str] , Field(default = None ,gt=0)]
    gender: Annotated[Optional[Literal['male','female','preferred not to say']] , Field(default=None)]
    height: Annotated[Optional[float],Field(default=None,gt=0)]
    weight: Annotated[Optional[float],Field(default=None,gt=0)]


def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data  
def save_data(data):
    with open('patients.json' , 'w') as f :
        json.dump(data,f)

@app.get("/")
def hello():
    return {'message' : 'Patient Managment System API'}
@app.get('/about')
def about():
    return {'message' : 'A fully functional API to manage your patient records'}
@app.get('/view')
def view():
    data = load_data()
    return data 
@app.get('/patient/{patient_id}') 
def view_patient(patient_id: str = Path(..., description = 'ID of the patient in the DB',example = 'P001')):
    # load all the patients 
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail = 'Patient not found') 
@app.get('/sort')
def sort_patients(sort_by: str = Query(... , dscription = 'Sort on the basis of height , weight or bmi') , order: str = Query('asc' , description = 'sort in asc or desc order')) :
    valid_fields = ['height','weight','bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code = 400 , detail= f'Invalid field select from {valid_fields}')
    if order not in ['asc' , 'desc']:
        raise HTTPException(status_code = 400, detail = 'Invalid order select between asc and desc')
    data  = load_data()
    sort_order = True if order == 'desc' else False 
    sorted_data = sorted(my_dict.values() , key=lambda x: x.get(sort_by,0),reverse=sort_order)
    return sorted_data

@app.post('/create') 
def create_patient(patient: Patient):
    #load existing data 
    data = load_data()
    #check if the patient if the patient already exists 
    if patient.id in data :
        raise HTTPException(status_code = 400 , detail = 'Patient already exists')
    #new patient add to the DB  
    data[patient.id] = patient.model_dump(exclude = ['id'])
    # save into the json file 
    save_data(data)
    return JSONResponse(status_code = 201,content = {'message':'patient created successfully'})

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate ):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code = 404 , detail = 'Patient not found')
    existing_patient_info = data[patient_id]
    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existing_patient_info[key] = value

    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)
    existing_patient_info = patient_pydantic_object.model_dump(exclude={'id'})


    data[patient_id] = existing_patient_info    

    save_data(data)

    return JSONResponse(status_code = 200 , content = {'message':'Patient Updated'})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    #load data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200,content = {'message': 'Patient Deleted'})
 