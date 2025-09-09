import cv2 as cv
import mediapipe as mp
import time
import numpy as np
import copy
import pylsl
import winsound
import os
from datetime import datetime


def find_body(landmarks, img, threshold = 0.65):
    angle1 = np.float64(0)
    angle2 = np.float64(0)
    img_height, img_width, img_color = img.shape[0], img.shape[1], img.shape[2]
    landmark_point = {13:None,11:None,23:None}
    for i, landmark in enumerate(landmarks.landmark):
        if i in [11,13,23] and landmark.visibility > threshold:
            landmark_x = min(int(landmark.x * img_width), img_width - 1)
            landmark_y = min(int(landmark.y * img_height), img_height - 1)
            # landmark_z = landmark.z
            landmark_point[i] = (landmark_x, landmark_y)
            cv.circle(img, (landmark_x, landmark_y), 5, (0, 255, 0), 2)


    if not None in landmark_point.values():
        # sholder to elbow
        cv.line(img, landmark_point[11], landmark_point[13],
                    (0, 255, 0), 2)
        cv.line(img, landmark_point[13], landmark_point[15],
                    (0, 255, 0), 2)
        cv.line(img, landmark_point[11],landmark_point[23],
                    (0, 255, 0),2)
        es = np.array(landmark_point[11]) - np.array(landmark_point[13])
        ew = np.array(landmark_point[15]) - np.array(landmark_point[13])

        ea = np.array(landmark_point[13]) - np.array(landmark_point[11])
        eb = np.array(landmark_point[23]) - np.array(landmark_point[11])

        angle1 = np.arccos(np.dot(es, ew) / (np.linalg.norm(es) * np.linalg.norm(ew))) * 180.0 / np.pi
        angle2 = np.arccos(np.dot(ea, eb) / (np.linalg.norm(ea) * np.linalg.norm(eb))) * 180.0 / np.pi
        
        
        cv.putText(img, f"{angle1:.3f}",
                        landmark_point[13],
                        cv.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2,
                        cv.LINE_AA)
        cv.putText(img, f"{angle2:.3f}",
                        landmark_point[11],
                        cv.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2,
                        cv.LINE_AA)
        return img, angle1, angle2
    else:
        return img, None, None


def record_preparation(cap, pose_est):
    ret, frame = cap.read()
    prev_frame_t = 0
    if ret:
        #process
        frame = cv.flip(frame, 1)
        results = pose_est.process(cv.cvtColor(frame, cv.COLOR_BGR2RGB))
        if results.pose_landmarks != None:
            proc_frame, angle1,angle2 = find_body(results.pose_landmarks, copy.deepcopy(frame))
            new_frame_t = time.time()
            fps = '{}'.format(int(1 / (new_frame_t - prev_frame_t)))
            cv.putText(proc_frame, fps, (7, 70), 
                        cv.FONT_HERSHEY_SIMPLEX , 3, 
                        (100, 255, 0), 3, cv.LINE_AA)
            cv.imshow("frame", proc_frame)
            prev_frame_t = new_frame_t
        else:
            angle1 = -99
            angle2 = -99
            new_frame_t = time.time()
            fps = '{}'.format(int(1 / (new_frame_t - prev_frame_t)))
            cv.putText(frame, fps, (7, 70), 
                        cv.FONT_HERSHEY_SIMPLEX , 3, 
                        (100, 255, 0), 3, cv.LINE_AA)
            cv.imshow("frame", frame)
            prev_frame_t = new_frame_t


    return np.array(angle1), np.array([angle2])


    

def record_flex_extension(cap, pose_est, timeout = 2.0):
    #for FPS calculation
    new_frame_t = 0
    prev_frame_t = 0
    angs1 = []
    angs2 = []
    st = time.time()
    ed = 0

    #flush buffer

    while True:
        ret, frame = cap.read()
        frame = cv.flip(frame, 1)
        if ret:
            #process
            results = pose_est.process(cv.cvtColor(frame, cv.COLOR_BGR2RGB))
            if results.pose_landmarks != None:
                proc_frame, angle1, angle2 = find_body(results.pose_landmarks, copy.deepcopy(frame))
                angs1.append(angle1)
                angs2.append(angle2)
                new_frame_t = time.time()
                fps = '{}'.format(int(1 / (new_frame_t - prev_frame_t)))
                cv.putText(proc_frame, fps, (7, 70), 
                           cv.FONT_HERSHEY_SIMPLEX , 3, 
                           (100, 255, 0), 3, cv.LINE_AA)
                cv.imshow("frame", proc_frame)
                prev_frame_t = new_frame_t
            else:
                angs1.append(-99)
                angs2.append(-99)
                new_frame_t = time.time()
                fps = '{}'.format(int(1 / (new_frame_t - prev_frame_t)))
                cv.putText(frame, fps, (7, 70), 
                           cv.FONT_HERSHEY_SIMPLEX , 3, 
                           (100, 255, 0), 3, cv.LINE_AA)
                cv.imshow("frame", frame)
                prev_frame_t = new_frame_t


            #stop recorindg as timeout
            ed = time.time()
            if (ed - st) > timeout:

                break
            ed = st
            if cv.waitKey(1) & 0xFF == ord('q'):
                break
    return np.array(angs1), np.array(angs2)


def main(subj = "S1", runs = 3, _id = 1):
    mp_pose = mp.solutions.pose
    pose_est = mp_pose.Pose(
        enable_segmentation = True, 
        model_complexity = 1,
        min_detection_confidence = 0.6,
        min_tracking_confidence = 0.6
    )

    cap = cv.VideoCapture(0, cv.CAP_DSHOW)
    #for recorindg timing control

    start_t = 0
    curr_t = 0
    is_flex = True #start with flexion motion
    start_t = time.time()
    #variable for storing the data
    angles1 = np.array([])
    angles2 = np.array([])
    
    #iteration control
    cnt = 0
    is_started = False
    while True:
        if cnt < runs:
            curr_t = time.time()

            if (curr_t - start_t > 3.0) and is_started: #record flex or extendtion
            
                winsound.PlaySound(os.path.join(os.getcwd(), 'assert', 'beep-07a.wav'), 
                                winsound.SND_FILENAME | winsound.SND_ASYNC)
                start_t = curr_t
                a1, a2 = record_flex_extension(cap, pose_est, timeout=2.0)
                k = 1 if is_flex else 2
                cnt += 1
                is_flex ^= 1 #toggle key
                print(f"Done/remains : {cnt:2d}/{runs:2d}")

            else: #record idle
                a1,a2 = record_preparation(cap, pose_est)
    
                print("No")

            angles1 = np.append(angles1, a1) if angles1.size else a1
            angles2 = np.append(angles2, a2) if angles2.size else a2
         
            

        else:
          
            np.save(f'CapiLab-dataset3b/{subj}_angles1_{_id}', angles1, allow_pickle=True)
            np.save(f'CapiLab-dataset3b/{subj}_angles2_{_id}', angles2, allow_pickle=True)
            break
        
        if cv.waitKey(1) & 0xFF == ord('q'):
            break
        elif cv.waitKey(1) & 0xFF == ord('s'):
            print("START!!!!!!")
            is_started = True

    return angles1, angles2


if __name__ == "__main__":
    subj = 'TEST'
    runs = 10 #how many time should trial run
    _id = 0 #session id
    a1,a2 = main(subj=subj, runs=runs, _id = _id)
    with open('record_info.txt', 'a+') as f:
        info = "\n{},{},{},{},{},{}".format(subj, _id, runs, datetime.now(),len(a1),len(a2))
        f.write(info)



    