from fastapi import FastAPI
from fastapi.responses import FileResponse
from database import engine, Base, SessionLocal
import models
import pandas as pd

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# -----------------------------------
# ROLE-BASED ACCESS
# -----------------------------------

fake_user = {
    "username": "admin",
    "role": "admin"
}

def check_admin():
    if fake_user["role"] != "admin":
        return {"error": "Access Denied"}

# -----------------------------------
# ROOT API
# -----------------------------------

@app.get("/")
def read_root():
    return {"message": "API is working"}

# -----------------------------------
# CREATE Ticket
# -----------------------------------

@app.post("/tickets")
def create_ticket(title: str, status: str):
    db = SessionLocal()

    try:
        new_ticket = models.Ticket(
            title=title,
            status=status
        )

        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

        return new_ticket

    finally:
        db.close()

# -----------------------------------
# READ Tickets
# -----------------------------------

@app.get("/tickets")
def get_tickets():
    db = SessionLocal()

    try:
        tickets = db.query(models.Ticket).all()
        return tickets

    finally:
        db.close()

# -----------------------------------
# UPDATE Ticket
# -----------------------------------

@app.put("/tickets/{ticket_id}")
def update_ticket(ticket_id: int, title: str, status: str):
    db = SessionLocal()

    try:
        ticket = db.query(models.Ticket).filter(
            models.Ticket.id == ticket_id
        ).first()

        if not ticket:
            return {"error": "Ticket not found"}

        ticket.title = title
        ticket.status = status

        db.commit()
        db.refresh(ticket)

        return ticket

    finally:
        db.close()

# -----------------------------------
# DELETE Ticket
# -----------------------------------

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):

    # Role check
    check_admin()

    db = SessionLocal()

    try:
        ticket = db.query(models.Ticket).filter(
            models.Ticket.id == ticket_id
        ).first()

        if not ticket:
            return {"error": "Ticket not found"}

        db.delete(ticket)
        db.commit()

        return {"message": "Ticket deleted successfully"}

    finally:
        db.close()

# -----------------------------------
# FILTER FEATURE
# -----------------------------------

@app.get("/filter")
def filter_tickets(status: str):
    db = SessionLocal()

    try:
        tickets = db.query(models.Ticket).filter(
            models.Ticket.status == status
        ).all()

        return tickets

    finally:
        db.close()

# -----------------------------------
# ANALYTICS FEATURE
# -----------------------------------

@app.get("/analytics")
def analytics():
    db = SessionLocal()

    try:
        total_tickets = db.query(models.Ticket).count()

        open_tickets = db.query(models.Ticket).filter(
            models.Ticket.status == "Open"
        ).count()

        closed_tickets = db.query(models.Ticket).filter(
            models.Ticket.status == "Closed"
        ).count()

        return {
            "Total Tickets": total_tickets,
            "Open Tickets": open_tickets,
            "Closed Tickets": closed_tickets
        }

    finally:
        db.close()

# -----------------------------------
# EXPORT CSV FEATURE
# -----------------------------------

@app.get("/export")
def export_data():

    db = SessionLocal()

    try:
        tickets = db.query(models.Ticket).all()

        data = []

        for ticket in tickets:
            data.append({
                "ID": ticket.id,
                "Title": ticket.title,
                "Status": ticket.status
            })

        df = pd.DataFrame(data)

        file_name = "ticket_report.csv"

        df.to_csv(file_name, index=False)

        return FileResponse(
            path=file_name,
            filename=file_name,
            media_type='text/csv'
        )

    finally:
        db.close()