import json 
import boto3
import io # Pr manipuler des données en mémoire
from PIL import Image # Pillow pour redimensionner
import os 


# config clien S3

s3_client = boto3.client (
    "s3",
    endpoint_url="http://localhost:4566",  # URL de LocalStack
    aws_access_key_id="test",  
    aws_secret_access_key="test",
    region_name="us-east-1"
)

# Constantes

SIZES = {
    "thumbnail": (150, 150),
    "medium": (800, 600),
    "large": (1920, 1080)
}

# Nom du bucket ou stocker les images redimensionnes

RESIZED_BUCKET = "resized-images"

# Fonction principale du Lambda (entrée)

def lambda_handler(event, context):
    try: 
        record = event["Records"][0]

        source_bucket = record["s3"]["bucket"]["name"]

        object_key = record["s3"]["object"]["key"]

        print (f"Nouvelle image downloaded: {object_key}")
        print (f"Source bucket: {source_bucket}")


        # Dl l'image depuis S3

        response = s3_client.get_object(Bucket=source_bucket, Key=object_key)
        image_data = response["Body"].read()

        print(f"Image downloaded from S3 size: {len(image_data)} bytes")


        # Ouvrir l'image avec Pillow

        image_stream = io.BytesIO(image_data)
        original_image = Image.open(image_stream)

        original_width, original_height = original_image.size
        print(f"Original image size: {original_width}x{original_height}")

        image_format = original_image.format
        print(f"Original image format: {image_format}")

        # Redimensionner et uploader chaque taille

        resized_urls = {}
        for size_name, dimensions in SIZES.items():
            print(f"Redimensionnement de l'image en taille: {size_name} avec dimensions: {dimensions}")

            resized_image = original_image.resize(dimensions, Image.LANCZOS)

            output_stream = io.BytesIO()
            resized_image.save(output_stream, format=image_format, quality=85)
            output_stream.seek(0) # Revenir au début du flux

            file_name_without_ext, file_extension = os.path.splitext(object_key)

            resized_key = f"{file_name_without_ext}_{size_name}{file_extension}"

            print(f"Uploading resized image to S3 with key: {RESIZED_BUCKET}/{resized_key}")

            # upload l'image redimensionnée vers S3

            s3_client.put_object(
                Bucket=RESIZED_BUCKET,
                Key=resized_key,
                Body=output_stream.getvalue(),
                ContentType=f"image/{image_format.lower()}"
            )

            url = f"http://localhost:4566/{RESIZED_BUCKET}/{resized_key}"
            resized_urls[size_name] = url
            print(f"{size_name} image uploaded successfully.")

        # Retourner  des images redimensionnées

        response_body = {
            "message" : "Images resized succesfully !",
            "original_key": object_key,
            "resized_urls": resized_urls
        }

        return {
            "statusCode": 200,
            "body": json.dumps (response_body)
        }
    
    # gestion des erreurs 
    except KeyError as e: 
        print (f"Error : Missing key in event data - {str(e)}")
        return {
            "statusCode": 400,
            "body": json.dumps ({"error": f"Missing key in event data - {str(e)}"})
        }
    except Exception as e:
        print (f"Unexpected error: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps ({"error": f"Unexpected error: {str(e)}"})
        }