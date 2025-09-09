import threading
from kortex_api.autogen.client_stubs.BaseClientRpc import BaseClient
from kortex_api.autogen.client_stubs.BaseCyclicClientRpc import BaseCyclicClient
from kortex_api.autogen.messages import Base_pb2
# import Main.Robot_Moving.utilities as utilities
import time
import argparse
# import utilities 
import utilities

TIMEOUT_DURATION = 20


class Movement:
    def __init__(self, parse, Class) -> None:
        with utilities.DeviceConnection.createTcpConnection(parse) as router:
            self.TIMEOUT_DURATION = 20
            self.base = BaseClient(router)
            self.base_cyclic = BaseCyclicClient(router)

            self.Move_To_HomePosition()

            if Class == 0:                #close arm
                self.CloseArm()
            elif Class == 1:              #open arm
                self.OpenArm()
            elif Class == 2:              #close hand
                self.Gripper(0)
            elif Class == 3:              #open hand
                self.Gripper(1)
    
    def check_for_end_or_abort(self, event):
        def check(notification, event = event):
            print("EVENT : " + Base_pb2.ActionEvent.Name(notification.action_event))
            if notification.action_event == Base_pb2.ACTION_END or notification.action_event == Base_pb2.ACTION_ABORT: event.set()
        return check


    def Gripper(self, thureshhold) -> None:
        gripper_command = Base_pb2.GripperCommand()
        finger = gripper_command.gripper.finger.add()
        finger.finger_identifier = 1
    
        gripper_command.mode = Base_pb2.GRIPPER_POSITION
        finger.value = thureshhold
        self.base.SendGripperCommand(gripper_command)
        time.sleep(1.7)
        

    def OpenArm(self,base):
        
        print("Starting angular action movement ...")
        action = Base_pb2.Action()
        action.name = "Example angular action movement"
        action.application_data = ""

        actuator_count = base.GetActuatorCount()
        print(actuator_count.count, type(actuator_count.count))

        # Place arm straight up
        for joint_id in range(actuator_count.count):            
            print(joint_id, type(joint_id))
            joint_angle = action.reach_joint_angles.joint_angles.joint_angles.add()
            joint_angle.joint_identifier = joint_id
            
            if joint_id == 0:
                joint_angle.value = 359
                
            elif joint_id == 1: 
                joint_angle.value = 15

            elif joint_id == 2: 
                joint_angle.value = 180

            elif joint_id == 3: 
                joint_angle.value = 230

            elif joint_id == 4: 
                joint_angle.value = 0

            elif joint_id == 5: 
                joint_angle.value = 30

            elif joint_id == 6: 
                joint_angle.value = 90



            else:
                joint_angle.value = 0


        # joint_angle = action.reach_joint_angles.joint_angles.joint_angles.add()
        # joint_angle.joint_identifier = 6
        # joint_angle.value = 30


        event = threading.Event()
        notification_handle = base.OnNotificationActionTopic(
            self.check_for_end_or_abort(event),
            Base_pb2.NotificationOptions()
        )
        
        print("Executing action")
        base.ExecuteAction(action)

        print("Waiting for movement to finish ...")
        finished = event.wait(TIMEOUT_DURATION)
        base.Unsubscribe(notification_handle)

        if finished:
            print("Angular movement completed")
        else:
            print("Timeout on action notification wait")
        return finished



    def CloseArm(self,base):
        
        print("Starting angular action movement ...")
        action = Base_pb2.Action()
        action.name = "Example angular action movement"
        action.application_data = ""

        actuator_count = base.GetActuatorCount()
        print(actuator_count.count, type(actuator_count.count))

        # Place arm straight up
        for joint_id in range(actuator_count.count):            
            print(joint_id, type(joint_id))
            joint_angle = action.reach_joint_angles.joint_angles.joint_angles.add()
            joint_angle.joint_identifier = joint_id
            
            if joint_id == 0:
                joint_angle.value = 359
                
            elif joint_id == 1: 
                joint_angle.value = 15

            elif joint_id == 2: 
                joint_angle.value = 180

            elif joint_id == 3: 
                joint_angle.value = 230

            elif joint_id == 4: 
                joint_angle.value = 0

            elif joint_id == 5: 
                joint_angle.value = 30

            elif joint_id == 6: 
                joint_angle.value = 90



            else:
                joint_angle.value = 0


        # joint_angle = action.reach_joint_angles.joint_angles.joint_angles.add()
        # joint_angle.joint_identifier = 6
        # joint_angle.value = 30


        event = threading.Event()
        notification_handle = base.OnNotificationActionTopic(
            self.check_for_end_or_abort(event),
            Base_pb2.NotificationOptions()
        )
        
        print("Executing action")
        base.ExecuteAction(action)

        print("Waiting for movement to finish ...")
        finished = event.wait(TIMEOUT_DURATION)
        base.Unsubscribe(notification_handle)

        if finished:
            print("Angular movement completed")
        else:
            print("Timeout on action notification wait")
        return finished
     

    



    def Move_To_HomePosition(self) -> None:
        # Make sure the arm is in Single Level Servoing mode
        base_servo_mode = Base_pb2.ServoingModeInformation()
        base_servo_mode.servoing_mode = Base_pb2.SINGLE_LEVEL_SERVOING
        self.base.SetServoingMode(base_servo_mode)
        
        # Move arm to ready position
        action_type = Base_pb2.RequestedActionType()
        action_type.action_type = Base_pb2.REACH_JOINT_ANGLES
        action_list = self.base.ReadAllActions(action_type)
        action_handle = None
        for action in action_list.action_list:
            if action.name == "Home":
                action_handle = action.handle
        if action_handle == None:
            print("Can't reach safe position. Exiting")

        event = threading.Event()
        notification_handle = self.base.OnNotificationActionTopic(
            self.check_for_end_or_abort(event),
            Base_pb2.NotificationOptions()
        )
        self.base.ExecuteActionFromReference(action_handle)
        finished = event.wait(self.TIMEOUT_DURATION)
        self.base.Unsubscribe(notification_handle)
        if finished:
            # self.Gripper(0)
            pass
        else:
            print("Timeout on action notification wait")

  

   
        
    

# if __name__ == '__main__':
#     import argparse
#     import utilities

#     parse_ = argparse.ArgumentParser()
#     parse = utilities.parseConnectionArguments(parse_)
#     # for i in range(0, 4):
#     Movement(parse, Class = 4)