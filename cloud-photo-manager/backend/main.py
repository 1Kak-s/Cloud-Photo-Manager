from fastapi import FastAPI, UploadFile, File, Depends, HTTPException # type: ignore
from fastapi.middleware.cors import CORSMiddleware # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import Session # type: ignore
import boto3 # type: ignore
from datetime import datetime
import os

from .database import engine, get_db, Base
from .models import Image

# Créer les tables dans la DB
Base.metadata.create_all(bind=engine)

# Initialiser FastAPI
app = FastAPI(title="Cloud Photo API")

# CORS  frontend puisse appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Client S3 (LocalStack)
LOCALSTACK_URL = os.getenv("LOCALSTACK_URL", "http://localhost:4566")

s3_client = boto3.client(
    's3',
    endpoint_url=LOCALSTACK_URL,
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

BUCKET_NAME = "cloud-photo-bucket"

# ENDPOINTS

@app.get("/")
def root():
    return {"message": "Cloud Photo API is running!"}

@app.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload une image dans S3 et sauvegarde les métadonnées
    """
    try:
        # Lire le contenu du fichier EN MÉMOIRE
        contents = await file.read()
        file_size = len(contents)
        
        # Générer un nom unique
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        s3_key = f"{timestamp}_{file.filename}"
        
        # Upload vers S3 (en utilisant le contenu en mémoire)
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=contents,
            ContentType=file.content_type
        )
        
        # Sauvegarder dans la DB
        db_image = Image(
            filename=file.filename,
            s3_key=s3_key,
            file_size=file_size,
            content_type=file.content_type
        )
        db.add(db_image)
        db.commit()
        db.refresh(db_image)
        
        return {
            "message": "Image uploaded successfully",
            "image_id": db_image.id,
            "filename": file.filename,
            "s3_key": s3_key
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/images")
def get_images(db: Session = Depends(get_db)):
    """
    Récupère la liste de toutes les images
    """
    images = db.query(Image).all()
    
    # Générer les URLs présignées pour chaque image
    images_with_urls = []
    for img in images:
        try:
            url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': BUCKET_NAME, 'Key': img.s3_key},
                ExpiresIn=86400  # URL valide 24h
            )
            url = url.replace("http://localstack:4566", "http://localhost:4566")

            images_with_urls.append({
                "id": img.id,
                "filename": img.filename,
                "upload_date": img.upload_date,
                "file_size": img.file_size,
                "url": url
            })
        except:
            continue
    
    return {"images": images_with_urls}
