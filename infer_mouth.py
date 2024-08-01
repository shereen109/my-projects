import cv2
import mediapipe as mp
import numpy as np 
import warnings
import time
import os
from keras.models import load_model


# from mm import MediapipeDetector,Model_load


class MediapipeDetector():
    def __init__(self):    
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mouth_landmark=[61, 146, 91, 181, 84, 17, 314, 405, 321, 375,270,269,267,0,37,39,40]

        self.face_mesh = self.mp_face_mesh.FaceMesh(static_image_mode=False,max_num_faces=1,min_detection_confidence=0.5,min_tracking_confidence=0.5 )
    def visualise(self, img, detected_face):
        # Extract mouth landmarks
        mouth_landmarks = [detected_face.landmark[i] for i in self.mouth_landmark]

        for landmark in mouth_landmarks: 
            # Convert landmark coordinates to pixel values
            x = int(landmark.x * img.shape[1])
            y = int(landmark.y * img.shape[0])
            # Draw circles on mouth key points
            cv2.circle(img, (x, y), 3, (0, 255, 0), cv2.FILLED)
        return img


    def detect(self, img, visualise=False):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(img_rgb)
        
        if results.multi_face_landmarks:
            detected_face = results.multi_face_landmarks[0]
            #print('list detected_face: ', list(detected_face))
            print('detected_face: ', detected_face)
            print(type(detected_face))
            if visualise:
                img = self.visualise(img, detected_face)
            return img, detected_face
        else:
            warnings.warn('No face detected !!')
            return img, None, 


    def crop_mouth(self, img, landmarks, mouth_landmark=[]):
        image_height, image_width, _ = img.shape
        mouth_landmarks = []
    
        for landmark_index in mouth_landmark:
          mouth_landmarks.append(landmarks[landmark_index])
        
        mouth_points = [(int(landmark.x * image_width), int(landmark.y * image_height)) for landmark in mouth_landmarks]
         
        # bounding box 
        x_min = min([point[0] for point in mouth_points])
        x_max = max([point[0] for point in mouth_points])
        y_min = min([point[1] for point in mouth_points])
        y_max = max([point[1] for point in mouth_points])
 
        mouth_image = img[y_min:y_max, x_min:x_max] #crop region
        return mouth_image
class Model_load:
    def __init__(self,model_path):
        self.model=load_model(model_path)
    def prdict(self,roi_mouth):
        roi_mouth=cv2.cvtColor(roi_mouth,cv2.COLOR_BGR2RGB)
        roi_mouth=cv2.resize(roi_mouth,(128,128))
        roi_mouth=roi_mouth.reshape((-1,128,128,3))
        return np.argmax(self.model.predict(roi_mouth),axis=-1)   

############################ main ######################################################


############################### read file#############

input_folder_path = "C:/Users/Lenovo/Downloads/project/mediapipe/test_input"
output_folder_path = "C:/Users/Lenovo/Downloads/project/mediapipe/output_media"
model_path = "C:/Users/Lenovo/Downloads/project/mediapipe/model(11).h5"
yawn=[]
detect = MediapipeDetector()
model = Model_load(model_path)

# Create output folder if it doesn't exist
if not os.path.exists(output_folder_path):
    os.makedirs(output_folder_path)

for filename in os.listdir(input_folder_path):
    if filename.endswith('.jpg') or filename.endswith('.png'):
        image_path = os.path.join(input_folder_path, filename)
        frame = cv2.imread(image_path)
        height, width = frame.shape[:2]

        frame, landmarks = detect.detect(frame, visualise=True)
        if landmarks is not None:
            mouth_landmark = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375,270,269,267,0,37,39,40]
            mouth_image = detect.crop_mouth(frame, landmarks.landmark, mouth_landmark)
            yawn = model.prdict(mouth_image)


            cv2.putText(frame, f"mouth state: {yawn}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
            
            if yawn == 0:
                cv2.putText(frame, "mouth state:open", (10, 400), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 1, cv2.LINE_AA)
            else :
                cv2.putText(frame, "mouth state:close", (10, height - 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 1, cv2.LINE_AA)

        output_path = os.path.join(output_folder_path, filename)
        cv2.imwrite(output_path, frame)
        
        cv2.imshow("image", frame)
        if cv2.waitKey(0) & 0xFF == ord('0'):
            break
        
cv2.destroyAllWindows()

print(" Process complete.")


