from flask import Flask, render_template, jsonify, request, session
import cv2
import mediapipe as mp
import numpy as np
import json
import base64
import os
from PIL import Image
import io

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'jewelry_ar_dev_key_change_in_production')

# Initialize MediaPipe
mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands
mp_face_mesh = mp.solutions.face_mesh
mp_pose = mp.solutions.pose

# Jewelry data with sample items
JEWELRY_DATA = {
    'rings': [
        {
            'id': 1,
            'name': 'Golden Diamond Ring',
            'price': '$299',
            'image': 'jewelry/ring1.png',
            'overlay': 'jewelry/ring1_overlay.png'
        },
        {
            'id': 2,
            'name': 'Silver Engagement Ring',
            'price': '$199',
            'image': 'jewelry/ring2.png',
            'overlay': 'jewelry/ring2_overlay.png'
        }
    ],
    'necklaces': [
        {
            'id': 3,
            'name': 'Pearl Necklace',
            'price': '$399',
            'image': 'jewelry/necklace1.png',
            'overlay': 'jewelry/necklace1_overlay.png'
        },
        {
            'id': 4,
            'name': 'Gold Chain Necklace',
            'price': '$599',
            'image': 'jewelry/necklace2.png',
            'overlay': 'jewelry/necklace2_overlay.png'
        }
    ],
    'earrings': [
        {
            'id': 5,
            'name': 'Diamond Studs',
            'price': '$499',
            'image': 'jewelry/earring1.png',
            'overlay': 'jewelry/earring1_overlay.png'
        },
        {
            'id': 6,
            'name': 'Gold Hoops',
            'price': '$179',
            'image': 'jewelry/earring2.png',
            'overlay': 'jewelry/earring2_overlay.png'
        }
    ],
    'bracelets': [
        {
            'id': 7,
            'name': 'Diamond Tennis Bracelet',
            'price': '$799',
            'image': 'jewelry/bracelet1.png',
            'overlay': 'jewelry/bracelet1_overlay.png'
        },
        {
            'id': 8,
            'name': 'Silver Chain Bracelet',
            'price': '$129',
            'image': 'jewelry/bracelet2.png',
            'overlay': 'jewelry/bracelet2_overlay.png'
        }
    ]
}

@app.route('/')
def catalog():
    """Main catalog page displaying all jewelry with images and prices"""
    return render_template('catalog.html', jewelry_data=JEWELRY_DATA)

@app.route('/try-on/<jewelry_type>/<int:jewelry_id>')
def try_on(jewelry_type, jewelry_id):
    """AR try-on page for specific jewelry item"""
    # Find the selected jewelry item
    selected_item = None
    if jewelry_type in JEWELRY_DATA:
        for item in JEWELRY_DATA[jewelry_type]:
            if item['id'] == jewelry_id:
                selected_item = item
                break
    
    if not selected_item:
        return "Jewelry item not found", 404
    
    # Store selected item in session
    session['selected_jewelry'] = selected_item
    session['jewelry_type'] = jewelry_type
    
    return render_template('try_on.html', 
                         jewelry_item=selected_item, 
                         jewelry_type=jewelry_type)

@app.route('/api/jewelry', methods=['GET'])
def get_jewelry_data():
    """API endpoint to get all jewelry data"""
    return jsonify(JEWELRY_DATA)

@app.route('/api/process-frame', methods=['POST'])
def process_frame():
    """Process camera frame and return landmark data for jewelry overlay"""
    try:
        data = request.json
        if not data or 'image' not in data:
            return jsonify({'success': False, 'error': 'Invalid request data'}), 400
            
        image_data = data['image']
        jewelry_type = data.get('jewelry_type', 'rings')
        
        # Validate jewelry type
        if jewelry_type not in ['rings', 'necklaces', 'earrings', 'bracelets']:
            return jsonify({'success': False, 'error': 'Invalid jewelry type'}), 400
        
        # Decode base64 image
        image_data = image_data.split(',')[1]  # Remove data:image/jpeg;base64,
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert PIL to OpenCV format
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        landmarks = []
        
        if jewelry_type == 'rings':
            # Hand detection for rings
            with mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            ) as hands:
                if hands:
                    results = hands.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
                
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Get ring finger tip (landmark 16)
                        ring_finger_tip = hand_landmarks.landmark[16]
                        landmarks.append({
                            'x': ring_finger_tip.x,
                            'y': ring_finger_tip.y,
                            'type': 'ring_finger'
                        })
        
        elif jewelry_type == 'earrings':
            # Face detection for earrings
            with mp_face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            ) as face_mesh:
                results = face_mesh.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
                
                if results.multi_face_landmarks:
                    for face_landmarks in results.multi_face_landmarks:
                        # Left ear (landmark 234) and right ear (landmark 454)
                        left_ear = face_landmarks.landmark[234]
                        right_ear = face_landmarks.landmark[454]
                        
                        landmarks.extend([
                            {
                                'x': left_ear.x,
                                'y': left_ear.y,
                                'type': 'left_ear'
                            },
                            {
                                'x': right_ear.x,
                                'y': right_ear.y,
                                'type': 'right_ear'
                            }
                        ])
        
        elif jewelry_type == 'necklaces':
            # Pose detection for necklaces
            with mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            ) as pose:
                results = pose.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
                
                if results.pose_landmarks:
                    # Neck area (between shoulders)
                    left_shoulder = results.pose_landmarks.landmark[11]
                    right_shoulder = results.pose_landmarks.landmark[12]
                    
                    # Calculate neck center
                    neck_x = (left_shoulder.x + right_shoulder.x) / 2
                    neck_y = min(left_shoulder.y, right_shoulder.y) - 0.05
                    
                    landmarks.append({
                        'x': neck_x,
                        'y': neck_y,
                        'type': 'neck'
                    })
        
        elif jewelry_type == 'bracelets':
            # Hand detection for bracelets (wrist area)
            with mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            ) as hands:
                results = hands.process(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
                
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Wrist landmark (landmark 0)
                        wrist = hand_landmarks.landmark[0]
                        landmarks.append({
                            'x': wrist.x,
                            'y': wrist.y,
                            'type': 'wrist'
                        })
        
        return jsonify({'success': True, 'landmarks': landmarks})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)