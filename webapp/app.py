from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, FileResponse
from typing import Optional
from pathlib import Path

from services.data_service import (
    get_kpis,
    get_total_alerts,
    cost_by_feature,
    cost_by_model,
    daily_spend_trend,
    alerts_by_type,
    alert_timeline,
    alert_table,
    top_users_by_cost,
    top_users_by_tokens,
    model_usage,
    model_cost,
    model_tokens,
    tokens_by_feature,
    daily_token_trend,
    token_breakdown,
    get_pipeline_health,
    get_recent_traces,
    get_top_users,
    get_system_health,
    model_latency,
    user_risk_scores,
    user_alerts,
    create_alert,
    get_trace_detail,
    latency_distribution,
    cost_distribution,
    token_distribution,
    model_comparison,
    simulation_kpis,
    daily_calls_trend,
    highest_cost_model,
    export_simulation_csv,
    model_summary
)

from datetime import datetime

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

# ==================================================
# OVERVIEW
# ==================================================

@app.get("/")
def overview(request: Request):

    kpis = get_kpis()

    health = get_pipeline_health()

    alerts = get_total_alerts()

    cost_trend = [
        [str(row[0]), row[1]]
        for row in daily_spend_trend()
    ]

    return templates.TemplateResponse(
        request=request,
        name="overview.html",
        context={
            "request": request,
            "kpis": kpis,
            "alerts": alerts,
            "health": health,
            "cost_trend": cost_trend,
            "request_trend": cost_trend,
            "latency_trend": cost_trend,
            "last_refresh": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    )

# ==================================================
# TRACES
# ==================================================

@app.get("/traces")
def traces(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="traces.html",
        context={
            "request": request,
            "traces": get_recent_traces()
        }
    )

@app.get("/trace/{call_id}")
def trace_detail(request: Request, call_id: int):

    trace = get_trace_detail(call_id)

    return templates.TemplateResponse(
        request=request,
        name="trace_detail.html",
        context={
            "request": request,
            "trace": trace
        }
    )

# ==================================================
# USERS
# ==================================================

@app.get("/users")
def users(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "request": request,
            "users": get_top_users().values.tolist(),
            "user_cost": top_users_by_cost(),
            "user_tokens": top_users_by_tokens()
        }
    )

# ==================================================
# MODELS
# ==================================================

@app.get("/models")
def models(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="models.html",
        context={
    "request": request,
    "model_usage": model_usage(),
    "model_cost": model_cost(),
    "model_tokens": model_tokens(),
    "model_latency": model_latency()
}
    )

# ==================================================
# COSTS
# ==================================================

@app.get("/costs")
def costs(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="costs.html",
        context={
            "request": request,
            "daily_spend": [
                [str(row[0]), row[1]]
                for row in daily_spend_trend()
            ],
            "cost_by_user": top_users_by_cost(),
            "cost_by_model": cost_by_model(),
            "cost_by_feature": cost_by_feature()
        }
    )

# ==================================================
# TOKENS
# ==================================================

@app.get("/tokens")
def tokens(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="tokens.html",
        context={
            "request": request,
            "token_features": tokens_by_feature(),
            "token_trend": [
                [str(row[0]), row[1]]
                for row in daily_token_trend()
            ],
            "token_break": token_breakdown(),
            "model_tokens": model_tokens()
        }
    )

# ==================================================
# ALERTS
# ==================================================

@app.get("/alerts")
def alerts(request: Request):

    alert_rows = [
        [
            row[0],
            str(row[1]) if row[1] else None,
            row[2],
            row[3]
        ]
        for row in alert_table()
    ]

    return templates.TemplateResponse(
        request=request,
        name="alerts.html",
        context={
            "request": request,
            "alert_rows": alert_rows,
            "alert_types": alerts_by_type(),
            "timeline": [
                [str(row[0]), row[1]]
                for row in alert_timeline()
            ]
        }
    )

# ==================================================
# HEALTH
# ==================================================

@app.get("/health")
def health(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="health.html",
        context={
            "request": request,
            "health": get_system_health(),
            "last_refresh": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    )

@app.get("/user-risk")
def user_risk(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="user_risk.html",
        context={
            "request": request,
            "cost_data": top_users_by_cost(),
            "risk_scores": user_risk_scores(),
            "user_alerts": user_alerts()
        }
    )

@app.get("/alert-simulator")
def alert_simulator(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="alert_simulator.html",
        context={
            "request": request
        }
    )

@app.post("/simulate/high-cost")
def simulate_high_cost():

    create_alert(
        "HIGH_COST_ALERT",
        "Critical"
    )

    return RedirectResponse(
        url="/alerts",
        status_code=303
    )

@app.post("/simulate/token-spike")
def simulate_token_spike():

    create_alert(
        "TOKEN_SPIKE_ALERT",
        "Warning"
    )

    return RedirectResponse(
        url="/alerts",
        status_code=303
    )

@app.post("/simulate/latency")
def simulate_latency():

    create_alert(
        "LATENCY_ALERT",
        "Critical"
    )

    return RedirectResponse(
        url="/alerts",
        status_code=303
    )

@app.get("/simulation")
def simulation(
    request: Request,
    model_id: Optional[int] = None
):

    return templates.TemplateResponse(
        request=request,
        name="simulation.html",
        context={

            "request": request,

            "selected_model": model_id,

            "latency_data":
                latency_distribution(model_id),

            "cost_data":
                cost_distribution(model_id),

            "token_data":
                token_distribution(model_id),

            "model_data":
                model_comparison(),

            "daily_calls":
                [
                    [str(x[0]), x[1]]
                    for x in daily_calls_trend(model_id)
                ],

            "kpis":
                simulation_kpis(model_id),

            "top_model":
                highest_cost_model(),

            "summary": model_summary(model_id)
        }
    )

@app.get("/simulation/export")
def download_simulation():

    csv_file = export_simulation_csv()

    print("CSV FILE =", csv_file)

    return FileResponse(
        path=csv_file,
        filename="simulation_export.csv",
        media_type="text/csv"
    )
