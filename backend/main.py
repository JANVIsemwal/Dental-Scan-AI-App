import io
import os
from fastapi import FastAPI, File, UploadFile, Response, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from ultralytics import YOLO
from PIL import Image
import uvicorn
import numpy as np
import cv2

# 🧩 Local module imports
import schemas
import security
from database import SessionLocal, User

# --------------------------------------------------------------------
# 🗄️ Database Dependency Utility
# --------------------------------------------------------------------
def get_db():
    """
    Creates a new database session for each request
    and ensures it closes properly afterward.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --------------------------------------------------------------------
# 🚀 Initialize FastAPI Application
# --------------------------------------------------------------------
app = FastAPI(title="Dental Cavity Detection API")

# --------------------------------------------------------------------
# 🌐 CORS Configuration
# --------------------------------------------------------------------
origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------------------------
# 🧠 Load YOLO Model
# --------------------------------------------------------------------
try:
    model = YOLO('best.pt')
    print("--- Model loaded successfully ---")
except Exception as e:
    print(f"!!! Error loading model: {e} !!!")
    model = None

# --------------------------------------------------------------------
# 🏠 Root Endpoint
# --------------------------------------------------------------------
@app.get("/")
def read_root():
    return {"message": "Welcome to the Dental Cavity Detection API!"}

# --------------------------------------------------------------------
# 👤 User Registration Endpoint
# --------------------------------------------------------------------
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Creates a new user with a unique username and securely hashed password.
    """
    # Check if the username already exists
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    # Hash the password using bcrypt
    hashed_password = security.get_password_hash(user.password)

    # Create a new User instance
    db_user = User(username=user.username, hashed_password=hashed_password)

    # Add and commit the new user to the database
    db.add(db_user)
    db.commit()

    # Refresh to get the generated ID
    db.refresh(db_user)

    return db_user

# --------------------------------------------------------------------
# 🦷 Prediction Endpoint
# --------------------------------------------------------------------
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if not model:
        return JSONResponse(status_code=500, content={"message": "Model is not loaded."})

    contents = await file.read()
    image = Image.open(io.BytesIO(contents)).convert("RGB") # Ensure 3 channels

    # --- Explicit Preprocessing ---
    # Convert PIL image to NumPy array for OpenCV
    image_np = np.array(image)
    
    # Resize the image to the required input size (e.g., 640x640)
    # This is a crucial step to match the training conditions
    resized_image = cv2.resize(image_np, (640, 640))
    # --------------------------

    # --- Debugging Info ---
    print("\n--- Running Model Prediction ---")
    results = model(resized_image) # Pass the resized image to the model
    print("--- Raw Model Results ---")
    if results:
        detected_boxes = results[0].boxes
        print(f"Detected {len(detected_boxes)} objects.")
        print(detected_boxes)
    print("---------------------------\n")

    # Draw bounding boxes on the image
    result_image_bgr = results[0].plot()
    result_image_rgb = result_image_bgr[..., ::-1]  # Convert BGR → RGB

    # Save the annotated image to memory
    buffer = io.BytesIO()
    Image.fromarray(result_image_rgb).save(buffer, format="JPEG")
    buffer.seek(0)

    return Response(content=buffer.getvalue(), media_type="image/jpeg")

# --------------------------------------------------------------------
# ▶️ Run the API
# --------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
