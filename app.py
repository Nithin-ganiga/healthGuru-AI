from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import uuid
import logging
from utils.image_desc import describe_image
from workflow.graph import build_workflow
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
import markdown

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(24))

# Configure CORS - restrict in production
CORS(app, origins=["http://localhost:5000", "http://127.0.0.1:5000"])

chatbot = build_workflow()

# Setup image upload path
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# File upload configuration
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_QUERY_LENGTH = 1000

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("ui.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        text_input = request.form.get("message", "").strip()
        image_file = request.files.get("image")
        
        # Validate text input length
        if text_input and len(text_input) > MAX_QUERY_LENGTH:
            return jsonify({
                "reply": f"Query too long. Maximum {MAX_QUERY_LENGTH} characters allowed."
            }), 400
        
        final_query = ""
        filepath = None

        # Handle image upload
        if image_file and image_file.filename:
            # Validate file type
            if not allowed_file(image_file.filename):
                return jsonify({
                    "reply": "Invalid file type. Please upload an image (PNG, JPG, JPEG, GIF, BMP)."
                }), 400
            
            # Check file size
            image_file.seek(0, os.SEEK_END)
            file_size = image_file.tell()
            if file_size > MAX_FILE_SIZE:
                return jsonify({
                    "reply": f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB."
                }), 400
            image_file.seek(0)
            
            # Generate unique filename to prevent collisions
            filename = secure_filename(image_file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            try:
                image_file.save(filepath)
                logger.info(f"Processing image: {unique_filename}")
                
                image_result = describe_image(filepath)

                if "description" in image_result:
                    final_query = image_result["description"]
                else:
                    return jsonify({
                        "reply": f"Image processing error: {image_result.get('error', 'Unknown error')}"
                    }), 500
            except Exception as e:
                logger.error(f"Image processing failed: {e}")
                return jsonify({"reply": "Failed to process image. Please try again."}), 500
            finally:
                # Clean up uploaded file
                if filepath and os.path.exists(filepath):
                    try:
                        os.remove(filepath)
                        logger.info(f"Cleaned up file: {unique_filename}")
                    except Exception as e:
                        logger.warning(f"Failed to clean up file {unique_filename}: {e}")

        # Combine text and image query
        if text_input:
            final_query = f"{text_input}. {final_query}" if final_query else text_input

        if not final_query:
            return jsonify({"reply": "Please provide a question or an image."}), 400

        # Generate or retrieve session-specific thread ID
        if 'thread_id' not in session:
            session['thread_id'] = str(uuid.uuid4())
            logger.info(f"Created new session with thread_id: {session['thread_id']}")
        
        thread_id = session['thread_id']
        logger.info(f"Processing query for thread {thread_id}: {final_query[:50]}...")

        # Invoke chatbot with session-specific thread
        input_data = {"question": HumanMessage(content=final_query)}
        result = chatbot.invoke(
            input=input_data,
            config={"configurable": {"thread_id": thread_id}}
        )

        raw_reply = result["messages"][-1].content if "messages" in result else "Sorry, something went wrong."

        # Convert markdown to HTML
        html_reply = markdown.markdown(raw_reply)
        
        logger.info(f"Successfully processed query for thread {thread_id}")

        return jsonify({"reply": html_reply})
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        return jsonify({"reply": "An error occurred while processing your request. Please try again."}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
