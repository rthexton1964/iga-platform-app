import os
import sys
from initial_data import init_db, create_synthetic_risk_data

print("Running database initialization on startup...")
init_db()
create_synthetic_risk_data()
print("Database initialization complete!")
