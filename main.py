from fastapi import FastAPI ,Path,HTTPException,Query
import json
from pydantic import BaseModel,computed_field,Field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse

class Patient(BaseModel):
    id:Annotated[str,Field(...,description='ID of patient',examples=['P001'])]
    name:Annotated[str,Field(...,description='Name of patient',examples=['Mercan'])]
    city:Annotated[str,Field(...,description='City where the patient is living',examples=['Lahore'])]
    age:Annotated[int,Field(...,gt=0,lt=120,description='Age of patient')]
    gender:Annotated[Literal['male','female','others'],Field(...,description='Gender of patient')]
    height:Annotated[float,Field(...,gt=0,description='height of the patient in metres')]
    weight:Annotated[float,Field(...,gt=0,description='weight of the patient in kgs')]
    
    
    @computed_field
    @property
    def bmi(self)->float:
     bmi=round(self.weight/(self.height**2),2)
     return bmi

    @computed_field
    @property
    def verdict(self)->str:
      if self.bmi<18.5:
        return 'Under wight'
      elif self.bmi <25:
        return 'Normal'
      elif self.bmi <25:
        return 'Normal'
      else:
        return 'obese'
    
class Patient_Update(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str], Field(default=None)]
    age:Annotated[Optional[int],Field(default=None)]
    gender:Annotated[Optional[str],Literal['male','female','others'],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None,gt=0)]
    weight:Annotated[Optional[float],Field(default=None,gt=0)]
    
app = FastAPI()

def load_data():
    with open('patients.json','r') as f:
     data=json.load(f)
     return data
 
def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)
        
        
@app.get("/") #defining route-->agr get request ayegi
def hello():
    return {'message':'Patient Management System API'}

@app.get("/about")
def about():
    return {'message':'Fully functional API to manage your patients records'}

@app.get("/view")
def view():
    data=load_data()
    return data

@app.get("/patient/{patient_id}")
def view_patient(patient_id:str =Path(..., description='ID of the patient in the DB',examples='P001')):
    #load all patients
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    #return {'error':'patient not found'}
    raise HTTPException(status_code=404,detail='Patient Not found')

@app.get("/sort")
def sort_patients(sort_by:str =Query(..., description='sort on the basis of height,weight or bmi'),
order:str =Query('asc',description='sort in ascending or descending order')):
    
    valid_fields = ['height','weight','bmi']
    
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, 
        detail='invalid field select from {valid_fields}')
    
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='Invalid seelct asc or desc')
    
    data =load_data()
    sort_order=True if order =='desc' else False
    
    sorted_data =sorted(data.values(),key=lambda x: x.get(sort_by,0),
                        reverse=sort_order) #reverse=True for descending
    return sorted_data

    
@app.post('/create')
def create_patient(patient:Patient):
    #load existing data
    data=load_data()
    #check if the patient arleady exist
    if patient.id in data:
        raise HTTPException(status_code=400,detail='patient arleady exists')
    # add new patient to database
    data[patient.id]=patient.model_dump(exclude=['id'])
    #save into json file
    save_data(data)
    
    return JSONResponse(status_code=201,content={'message':'patient created successfully'})
    
@app.put('/edit/{patient_id}')
def update_patient(patient_id:str,patient_update:Patient_Update):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='patient not found')
    existing_patient_info=data[patient_id]
    updated_patient_info=patient_update.model_dump(exclude_unset=True)
    
    for key,value in updated_patient_info.items():
        existing_patient_info[key]=value
    
    #existing_patient_infor->pydantic object->updated bmi &verdict
    existing_patient_info['id']=patient_id
    patient_pydantic_obj=Patient(**existing_patient_info)
    #pydantic_obj -> dict
    existing_patient_info=patient_pydantic_obj.model_dump(exclude='id')
    
    #add this dictionary to data
    data[patient_id]=existing_patient_info
    #save data
    save_data(data)
    
    return JSONResponse(status_code=200,content={'message':'patient updated'})
    
  
@app.delete('/delete/{patient_id}')
def update_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='patient not found')
    del data[patient_id]
    save_data(data)
    
    return JSONResponse(status_code=200,content={'message':'patient deleted'})       
        