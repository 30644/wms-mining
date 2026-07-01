import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Import and register all routes from the existing backend
from app.routes import auth, users, material, inventory, warehouse, inbound, inbound_business, outbound_business
from app.routes import request_routes, transfer_routes, scrap_routes, return_routes
from app.routes import approval_routes, purchase_routes, report_routes, reconciliation_routes
from app.routes import notification_routes, backup_routes, nc_config_routes, log_routes, system_config_routes
from app.routes import inventory_turnover_routes, slow_moving_routes, inventory_age_routes

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(material.router)
app.include_router(inventory.router, prefix="/api/inventory")
app.include_router(warehouse.router)
app.include_router(inbound.router)
app.include_router(inbound_business.router)
app.include_router(outbound_business.router)
app.include_router(request_routes.router)
app.include_router(transfer_routes.router)
app.include_router(scrap_routes.router)
app.include_router(return_routes.router)
app.include_router(approval_routes.router, prefix="/api/approval")
app.include_router(purchase_routes.router, prefix="/api")
app.include_router(report_routes.router)
app.include_router(reconciliation_routes.router)
app.include_router(notification_routes.router, prefix="/api")
app.include_router(backup_routes.router, prefix="/api/backup")
app.include_router(nc_config_routes.router)
app.include_router(log_routes.router)
app.include_router(system_config_routes.router)
app.include_router(inventory_turnover_routes.router)
app.include_router(slow_moving_routes.router)
app.include_router(inventory_age_routes.router)

# Add frontend static file serving
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    return {"message": "WMS API is running. Frontend: https://web-admin-six-gilt.vercel.app"}
