import os
import boto3
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

# Load secrets from .env
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/'

# Initialize S3 client with credentials from .env
s3 = boto3.client(
    's3',
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("AWS_SECRET_KEY"),
    region_name='ap-south-1'  # change if your S3 bucket is in a different region
)

# Your S3 bucket name
BUCKET = 'arushibucket'  #  replace with your actual bucket name

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        image = request.files['image']
        if image:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            # Upload to S3 with metadata and make it public
            s3.upload_file(
                Filename=os.path.join(app.config['UPLOAD_FOLDER'], filename),
                Bucket=BUCKET,
                Key=filename,
                ExtraArgs={
                    "Metadata": {
                        "uploader": "arushi",
                        "purpose": "image-gallery"
                    },
                    "ACL": "public-read",
                    "ContentType": image.content_type
                }
            )
            return redirect('/')

    # List all images in S3
    objects = s3.list_objects_v2(Bucket=BUCKET).get("Contents", [])
    image_urls = [f"https://{BUCKET}.s3.amazonaws.com/{obj['Key']}" for obj in objects]
    return render_template('index.html', images=image_urls)

if __name__ == '__main__':
    app.run(debug=True)
