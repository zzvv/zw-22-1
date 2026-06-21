from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth, users, customers, pets, health_records, kennels, boardings, daily_cares, staff, training_courses, training_orders, training_sessions, products, sale_orders, dashboard, wallets

Base.metadata.create_all(bind=engine)

app = FastAPI(title="宠物寄养训练中心 CRM", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(customers.router, prefix="/api/customers", tags=["客户"])
app.include_router(pets.router, prefix="/api/pets", tags=["宠物"])
app.include_router(health_records.router, prefix="/api/health-records", tags=["健康记录"])
app.include_router(kennels.router, prefix="/api/kennels", tags=["笼位"])
app.include_router(boardings.router, prefix="/api/boardings", tags=["寄养"])
app.include_router(daily_cares.router, prefix="/api/daily-cares", tags=["护理记录"])
app.include_router(staff.router, prefix="/api/staff", tags=["员工"])
app.include_router(training_courses.router, prefix="/api/training-courses", tags=["训练课程"])
app.include_router(training_orders.router, prefix="/api/training-orders", tags=["训练订单"])
app.include_router(training_sessions.router, prefix="/api/training-sessions", tags=["训练课时"])
app.include_router(products.router, prefix="/api/products", tags=["商品"])
app.include_router(sale_orders.router, prefix="/api/sale-orders", tags=["销售订单"])
app.include_router(wallets.router, prefix="/api/wallets", tags=["会员钱包"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["看板"])

@app.get("/")
def root():
    return {"message": "宠物寄养训练中心 CRM API"}
