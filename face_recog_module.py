# face_recog_module.py
import face_recognition
import cv2
import os
import numpy as np

class FaceRecognizer:
    def __init__(self, known_faces_dir="assets/known_faces"):
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces(known_faces_dir)

    def load_known_faces(self, directory):
        for filename in os.listdir(directory):
            if filename.endswith((".jpg", ".png")):
                img_path = os.path.join(directory, filename)
                image = face_recognition.load_image_file(img_path)
                encoding = face_recognition.face_encodings(image)
                if encoding:  # check if at least one face is found
                    self.known_face_encodings.append(encoding[0])
                    self.known_face_names.append(os.path.splitext(filename)[0])
        print("Loaded known faces:", self.known_face_names)

    def recognize_faces(self):
        cap = cv2.VideoCapture(0)
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            # FIX: pass face_locations explicitly
            face_encodings = face_recognition.face_encodings(rgb_frame, known_face_locations=face_locations, num_jitters=1)

            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                name = "Unknown"

                if self.known_face_encodings:
                    face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = self.known_face_names[best_match_index]

                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            cv2.imshow("AI Guard Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
    
    def recognize_faces_in_frame(self, frame):
        # Convert from BGR (OpenCV) to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Detect face locations
        face_locations = face_recognition.face_locations(rgb_frame)

        # Compute face encodings for detected faces
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
            name = "Unknown"

            # Find the best match
            if True in matches:
                best_match_index = np.argmin(face_recognition.face_distance(self.known_face_encodings, face_encoding))
                name = self.known_face_names[best_match_index]

            face_names.append(name)

        return face_locations, face_names
