# Overview

This is an AR Jewelry Try-On web application that allows customers to virtually try on jewelry items using computer vision and augmented reality. The application uses real-time camera feed with MediaPipe for hand and face detection to overlay jewelry items (rings and necklaces) onto the user's body. Built with Flask as the backend framework and vanilla JavaScript for frontend AR functionality, it provides an interactive e-commerce experience for jewelry shopping.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
- **Framework**: Flask web framework for lightweight server-side operations
- **Computer Vision**: MediaPipe integration for real-time hand, face, and pose detection
- **Image Processing**: OpenCV and PIL for image manipulation and overlay rendering
- **Session Management**: Flask sessions for user state management with configurable secret keys
- **Data Structure**: In-memory jewelry catalog stored as Python dictionaries

## Frontend Architecture
- **Template Engine**: Jinja2 templates for server-side rendering of HTML pages
- **Camera Integration**: WebRTC getUserMedia API for real-time video capture
- **AR Rendering**: HTML5 Canvas for overlay rendering with JavaScript-based frame processing
- **Performance Optimization**: Throttled frame processing (10 FPS) to prevent browser overload
- **Responsive Design**: CSS Grid layout for jewelry catalog display

## AR Try-On System
- **Detection Pipeline**: MediaPipe solutions for body part detection (hands for rings, face/pose for necklaces)
- **Overlay System**: Real-time canvas-based jewelry overlay positioning based on detected landmarks
- **Category-Specific Logic**: Different detection algorithms for different jewelry types (rings vs necklaces)
- **User Experience**: Step-by-step instructions tailored to jewelry category being tried on

## Data Management
- **Jewelry Catalog**: Structured data with product information, pricing, and image assets
- **Image Assets**: Separate overlay images optimized for AR rendering
- **Error Handling**: Graceful fallback to placeholder images when assets are missing

# External Dependencies

## Core Libraries
- **Flask**: Web framework for routing and template rendering
- **OpenCV (cv2)**: Computer vision library for image processing
- **MediaPipe**: Google's machine learning framework for real-time body detection
- **NumPy**: Numerical computing for array operations and image data manipulation
- **PIL (Pillow)**: Python Imaging Library for image processing tasks

## Frontend Technologies
- **WebRTC**: Browser API for camera access and real-time media streaming
- **HTML5 Canvas**: For real-time AR overlay rendering
- **CSS Grid**: For responsive jewelry catalog layout

## Development Dependencies
- **Base64**: For image data encoding/decoding
- **JSON**: For data serialization between frontend and backend
- **IO**: For in-memory file operations

## Browser Requirements
- Modern browsers with WebRTC support for camera access
- Canvas API support for overlay rendering
- ES6+ JavaScript features for async/await functionality