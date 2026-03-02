import cv2
from cvzone.HandTrackingModule import HandDetector
import cvzone
import time

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# Faster + stable detection
detector = HandDetector(detectionCon=0.7, maxHands=1)

keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"]]

finalText = ""

# -------- Button Class --------
class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.size = size
        self.text = text


# -------- Draw Buttons --------
def drawAll(img, buttonList):
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        cvzone.cornerRect(img, (x, y, w, h), 20, rt=0)
        cv2.rectangle(img, (x, y), (x + w, y + h),
                      (255, 0, 255), cv2.FILLED)
        cv2.putText(img, button.text, (x + 20, y + 60),
                    cv2.FONT_HERSHEY_PLAIN, 3,
                    (255, 255, 255), 3)
    return img


# -------- Create Buttons --------
buttonList = []
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        buttonList.append(Button([100 * j + 50,
                                  100 * i + 50], key))

# Back button on right side
buttonList.append(Button([1000, 350], "BACK", size=[200, 85]))

# -------- Click Control --------
clickTime = 0
cooldown = 0.25   # 250ms between clicks

while True:
    success, img = cap.read()
    if not success:
        break

    hands, img = detector.findHands(img)
    img = drawAll(img, buttonList)

    if hands:
        lmList = hands[0]['lmList']

        for button in buttonList:
            x, y = button.pos
            w, h = button.size

            if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:

                cv2.rectangle(img,
                              (x - 5, y - 5),
                              (x + w + 5, y + h + 5),
                              (175, 0, 175), cv2.FILLED)

                cv2.putText(img, button.text,
                            (x + 20, y + 60),
                            cv2.FONT_HERSHEY_PLAIN,
                            3, (255, 255, 255), 3)

                # Distance between index and middle finger
                l, _, _ = detector.findDistance(
                    (lmList[8][0], lmList[8][1]),
                    (lmList[12][0], lmList[12][1]),
                    img
                )

                if l < 30:
                    currentTime = time.time()

                    if currentTime - clickTime > cooldown:
                        clickTime = currentTime

                        if button.text == "BACK":
                            if len(finalText) > 0:
                                finalText = finalText[:-1]
                        else:
                            finalText += button.text

                        cv2.rectangle(img,
                                      (x, y),
                                      (x + w, y + h),
                                      (0, 255, 0), cv2.FILLED)

                        cv2.putText(img, button.text,
                                    (x + 20, y + 60),
                                    cv2.FONT_HERSHEY_PLAIN,
                                    3, (255, 255, 255), 3)

    # -------- Text Display Box (No Overlap) --------
    cv2.rectangle(img,
                  (50, 550),
                  (1200, 650),
                  (175, 0, 175), cv2.FILLED)

    cv2.putText(img, finalText,
                (60, 620),
                cv2.FONT_HERSHEY_PLAIN,
                4, (255, 255, 255), 4)

    cv2.imshow("Virtual Keyboard", img)
    cv2.waitKey(1)