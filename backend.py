from fastapi import FastAPI,HTTPException,Depends,Header
from pydantic import BaseModel
from sqlalchemy import create_engine,Column,String,Integer,ForeignKey,event
from sqlalchemy.orm import declarative_base,sessionmaker
from passlib.context import CryptContext
from sqlalchemy.engine import Engine
import datetime
import jwt
app=FastAPI()
a="sqlite:///./ticket_system.db"
engine=create_engine(a,connect_args={"check_same_thread":False})
@event.listens_for(Engine,"connect")
def set_sqlite_pragma(dbapi_connection,connection_record):
    cursor=dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
Sessionmaker=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    password=Column(String,index=True)
    role=Column(String,index=True)
class Ticket(Base):
    __tablename__="tickets"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String,index=True)
    status=Column(String,default="待处理")
    create_id=Column(Integer,ForeignKey("users.id"))
    handler_id=Column(Integer,ForeignKey("users.id"),nullable=True)
Base.metadata.create_all(bind=engine)
class RegisterData(BaseModel):
    username:str
    password:str
    role:str
class LoginData(BaseModel):
    username:str
    password:str
class TicketCreate(BaseModel):
    title:str
pwd_password=CryptContext(schemes=["bcrypt"],deprecated="auto")
def get_password(password:str):
    return pwd_password.hash(password)
def verify_password(password:str,hash_password:str):
    return pwd_password.verify(password,hash_password)
SECRET_KEY="ffokfnnjdsvndsldjvn_kaskkkksjefbvufdvs.dfvojd/dfdf/s/afa/"
ALGORITHM="HS256"
def create_token(data:dict):
    a=data.copy()
    b=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=2)
    a.update({"exp":b})
    jwt_token=jwt.encode(a,SECRET_KEY,algorithm=ALGORITHM)
    return jwt_token
def verify_token(token:str=Header(None)):
    if not token:
        raise HTTPException(status_code=401,detail="未带通行证,不给进")
    try:
        jwt_token=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        return jwt_token
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401,detail="通行证有效时间过期,请重新登录")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401,detail="检测到伪造的身份证,报警了!")
@app.post("/api/add/username")
async def api_add_username(registerdata:RegisterData):
    db=Sessionmaker()
    item=db.query(User).filter(User.username==registerdata.username).first()
    if item:
        db.close()
        raise HTTPException(status_code=400,detail="注册失败,已存在该账号")
    password=get_password(registerdata.password)
    items=User(username=registerdata.username,password=password,role=registerdata.role)
    db.add(items)
    db.commit()
    db.close()
    return{"message":"注册成功,快去登录吧!"}
@app.post("/api/add/password")
async def api_add_password(logindata:LoginData):
    db=Sessionmaker()
    item=db.query(User).filter(User.username==logindata.username).first()
    if not item:
        db.close()
        raise HTTPException(status_code=400,detail="未找到该账号")
    if verify_password(logindata.password,item.password):
        token=create_token({"name":logindata.username,"id":item.id,"role":item.role})
        db.close()
        return{"message":"登录成功","token":token,"role":item.role}
    db.close()
    raise HTTPException(status_code=401,detail="密码错误")
@app.delete("/api/delete/username/{username}")#这里还没加注销账号的权限设置,以后再加
async def api_delete_username(username:str,token_name:str=Depends(verify_token)):
    name=token_name["name"]
    db=Sessionmaker()
    item=db.query(User).filter(User.username==name).first()
    if not item:
        db.close()
        raise HTTPException(status_code=400,detail="未找到要注销的账号")
    db.delete(item)
    db.commit()
    db.close()
    return{"message":"注销成功"}
@app.post("/api/ticket/create")
async def api_ticket_create(ticketcreate:TicketCreate,token_name=Depends(verify_token)):
    id=token_name["id"]
    db=Sessionmaker()
    item=db.query(Ticket).filter(Ticket.title==ticketcreate.title).first()
    if item:
        db.close()
        raise HTTPException(status_code=400,detail="这个问题已存在,如要查看处理结果请前往查询功能")
    items=Ticket(title=ticketcreate.title,create_id=id)
    db.add(items)
    db.commit()
    db.close()
    return{"message":"上报成功"}
@app.get("/api/ticket/list")
async def api_ticket_handel(token_name=Depends(verify_token)):
    id=token_name["id"]
    db=Sessionmaker()
    item=db.query(User).filter(User.id==id).first()
    if not item:
        db.close()
        raise HTTPException(status_code=400,detail="未找到该账号")
    if item.role=="IT管理员":
        items=db.query(Ticket).all()
        if not items:
            db.close()
            raise HTTPException(status_code=404,detail="暂无工单")
        db.close()
        book=[{"ID":i.id,"问题":i.title,"状态":i.status,"提交人":i.create_id,"处理人":i.handler_id}for i in items]
        return book
    raise HTTPException(status_code=403,detail="查看失败,您不是IT管理员")
@app.put("/api/ticket/handel/{ticket_id}")
async def api_ticket_handel_id(ticket_id:int,token_name=Depends(verify_token)):
    id=token_name["id"]
    db=Sessionmaker()
    item=db.query(User).filter(User.id==id).first()
    if item:
        if item.role=="IT管理员":
            itemst=db.query(Ticket).filter(Ticket.id==ticket_id).first()
            if not itemst:
                db.close()
                raise HTTPException(status_code=404,detail="该工单不存在")
            itemst.status="处理中"
            itemst.handler_id=id
            db.commit()
            db.close()
            return{"message":"接单成功,正在处理"}
        db.close()
        raise HTTPException(status_code=403,detail="接单失败,您不是IT管理员")
    db.close()
    raise HTTPException(status_code=400,detail="未找到该账号")
@app.delete("/api/delete/create_id/{ticket_id}")
async def api_delete_create_id(ticket_id:int,token_name:str=Depends(verify_token)):
    id=token_name["id"]
    db=Sessionmaker()
    item=db.query(User).filter(User.id==id).first()
    if not item:
        raise HTTPException(status_code=400,detail="未找到该账号")
    if item.role=="IT管理员":
        items=db.query(Ticket).filter(Ticket.id==ticket_id).first()
        if not items:
            db.close()
            raise HTTPException(status_code=404,detail="工单不存在")
        db.delete(items)
        db.commit()
        db.close()
        return{"message":"该订单成功"}
    db.close()
    raise HTTPException(status_code=403,detail="完成订单失败,您不是IT管理员")