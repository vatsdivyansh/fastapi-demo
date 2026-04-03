from pydantic import BaseModel

class Address(BaseModel):
    city: str
    state: str 
    pin: str

class Patient(BaseModel):

    name: str 
    gender: str
    age: int 
    address: Address

address_dict = {'city':'gurgaon' ,'state':'haryana' , 'pin':'1222001' }
address1 = Address(**address_dict) 

patient1_dict = {'name':'Nitsih' , 'gender':'Male' , 'age':20 , 'address':address1},

patient1 = Patient(**patient1_dict)

# temp = patient1.model.dump()
# print(temp)

temp = patient1.model.dump_json()


