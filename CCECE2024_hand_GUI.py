import argparse
import utilities
from Movement_hand import Movement
from NN import NN_main
from filters import Filters

import sys
from PyQt5.QtCore import QTimer, Qt, pyqtSlot
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout,
                              QPushButton, QLabel)
import numpy as np
import os 
from pylsl import StreamInlet, resolve_byprop
import winsound
import warnings
import time
import pylsl

class MainWindow(QWidget):

    def __init__(self, args, parse):
        super().__init__()

        self.args = args
        self.parse = parse
        
        #self.clear = lambda : os.system('clear')
        self.beep = "play -V1 -q -n synth 0.15 sine 500 vol 3"

        #timestump
        self.rest_time = 3 #s
        self.Vp_time = 3 #s
        self.Vi_time = 3 #s


        
        self.setWindowTitle("Hand Open/Close")
        self.setStyleSheet("background-color: black")
        self.showMaximized()
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.image_label = QLabel()
        self.image_label.setStyleSheet('color: white;')
        self.image_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.image_label)

        self.button = QPushButton("Start an experiment.")
        self.button.setFont(QFont("Arial", 50))
        self.button.setStyleSheet('color: yellow')
        self.button.clicked.connect(self.OnStart)
        self.layout.addWidget(self.button)

        self.show_img_timer = QTimer(self)
        self.show_img_timer.setSingleShot(True)
        self.show_img_timer.timeout.connect(self.preparation)

        self.timer1 = QTimer(self)
        self.timer1.setSingleShot(True)
        self.timer1.timeout.connect(self.play_beep)

        self.timer2 = QTimer(self)
        self.timer2.setSingleShot(True)
        self.timer2.timeout.connect(self.finished)


        
        self.timer3 = QTimer(self)
        self.timer3.setSingleShot(True)
        self.timer3.timeout.connect(self.save_file)


    
    def OnStart(self): 
        self.button.setEnabled(False)

        stream = pylsl.resolve_byprop('type', 'EEG')
        self.inlet = pylsl.StreamInlet(stream[0])
    
        self.show_img_timer.start(10000)
     
        

    @pyqtSlot()        


    def preparation(self): #
        # self.clear()

        # winsound.Beep(440, 300)
        self.image_label.setText('Prepare your hands or arm')
        self.image_label.setFont(QFont("Arial", 40))
        self.image_label.setStyleSheet('color: red')
        winsound.Beep(440, 300)
        self.timer1.start(self.rest_time * 1000) #rest time 

    
    def play_beep(self): #move_hand
       
       runs = 0
       _, _ = self.inlet.pull_chunk()
       

       while runs < 1:    #runs
           
           self.image_label.clear()
           winsound.Beep(440, 300)
           time.sleep(3)
           
 
           self.timer2.start(self.Vp_time * 1000) 

           runs = runs+1

    
    def finished(self): 
        self.image_label.clear()
        self.image_label.setText('finished')
        self.image_label.setFont(QFont("Arial", 40))
        self.image_label.setStyleSheet('color: red')
    
        winsound.Beep(440, 300)
 
        self.timer3.start(self.Vi_time * 1000 + 200) 




    def save_file(self):
        # self.image_label.setText('Robot Moving...')
        self.image_label.setText('Robot Moving...')
        self.image_label.setFont(QFont("Arial", 40))
        self.image_label.setStyleSheet('color: white')
        winsound.Beep(440, 300)
        self.sampling_rate = 250

        # np.save('TEST_sample', sample)        


        sample,_= self.inlet.pull_chunk(max_samples = 750)

        eeg_chunk = np.array([sample])
        # eeg_data = np.delete(eeg_chunk, 750, 1) 
    
        eeg_data = eeg_chunk
        print(eeg_data.shape)
        # print(eeg_data)
        


        #filter--------------------------------------------------------------------------------------------------------------


        eeg_data = Filters(low = 8, high = 32, data_buffer = eeg_data).bandpass()
            



        #NN_Main____________________________________________
        if self.args.model != 'mock':
            PredictedTask = NN_main(eeg_data)
            print('ok')
        else:
            # PredictedTask = self.task[self.count] if self.args.random == False else np.random.randint(3, size=1)[0]
            print('warning!!')

        #Kinova Move_______________________________________\
        # Movement(self.parse, Class = PredictedTask)

        # time.sleep(1)

    
        
if __name__ == "__main__":
    parse_ = argparse.ArgumentParser()
    parse = utilities.parseConnectionArguments(parse_)

    args_ = argparse.ArgumentParser()
    args_.add_argument('--model', default='custom')
    args_.add_argument('--task', default=[0, 1])
    args_.add_argument('--random', default=False)
    args = args_.parse_args()
    print(args.model, args.task)

    app = QApplication(sys.argv)
    window = MainWindow(args, parse)
    window.show()
    sys.exit(app.exec_())

