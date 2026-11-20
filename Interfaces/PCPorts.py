# from core.Interface import *
# from concurrent.futures import ThreadPoolExecutor
# from utils.Timer import Timer


# class PCPorts(Interface):

#     def __init__(self, **kwargs):
#         super(PCPorts, self).__init__(**kwargs)
#         import serial
#         self.thread = ThreadPoolExecutor(max_workers=4)
#         serial_port = 'COM1'
#         self.serial = serial.serial_for_url(serial_port)
#         self.serial.dtr = False
#         self.timer = Timer()
#         self.frequency = 10

#     def sync_out(self, state=True):
#         self.serial.dtr = state

#     def opto_stim(self, duration, dutycycle):
#         self.thread.submit(self.__pwd_out, duration, dutycycle)

#     def __pwd_out(self, duration, dutycycle):
#         self.timer.start()
#         while self.timer.elapsed_time() < duration:
#             if (self.timer.elapsed_time() % (1000/self.frequency))*self.frequency/10 > dutycycle:
#                 state = False
#             else:
#                 state = True
#             self.serial.rts = state
#             sleep(0.0001)

from core.Interface import *
from concurrent.futures import ThreadPoolExecutor
from utils.Timer import Timer

import json, time
import threading
from queue import PriorityQueue


class PCPorts(Interface):

    thread_end, msg_queue, callbacks = threading.Event(), PriorityQueue(maxsize=1), True

    def __init__(self, **kwargs):
        super(PCPorts, self).__init__(**kwargs)
        import serial
        self.thread = ThreadPoolExecutor(max_workers=4)
        serial_port = '/dev/cu.usbmodem1101'
        self.serial = serial.serial_for_url(serial_port)
        self.serial.dtr = False
        self.timer = Timer()
        self.frequency = 10

        self.port = '/dev/cu.usbmodem1101'
        self.baud = 115200
        self.timeout = .001
        self.no_response = False
        self.timeout_timer = time.time()
        self.ser = serial.Serial(self.port, baudrate=self.baud)
        sleep(1)
        self.thread_runner = threading.Thread(target=self._communicator)
        self.thread_runner.start()

    def give_sound(self, sound_freq=40500, tone_volume=100, pulse_freq=0, duration=0):
        self.msg_queue.put(Message(type='Sound', cmd='on', duty_cycle=tone_volume, freq=sound_freq, pulse_freq=pulse_freq, duration=duration))

    def stop_sound(self):
        self.msg_queue.put(Message(type='Sound', cmd='off'))

    def sync_out(self, state=True):
        self.serial.dtr = state

    def opto_stim(self, duration, dutycycle):
        self.thread.submit(self.__pwd_out, duration, dutycycle)

    def cleanup(self):
        self.ser.close()  # Close the Serial connection

    def __pwd_out(self, duration, dutycycle):

        self.timer.start()
        while self.timer.elapsed_time() < duration:
            if (self.timer.elapsed_time() % (1000/self.frequency))*self.frequency/10 > dutycycle:
                state = False
            else:
                state = True
            self.serial.rts = state
            sleep(0.0001)

    def _communicator(self):
        while not self.thread_end.is_set():
            if not self.msg_queue.empty():
                msg = self.msg_queue.get().dict()
                self._write_msg(msg)  # Send it
            msg = self._read_msg()  # Read the response
            # if msg is not None and self.callbacks:
            #     response = self.ports[Port(type=msg['type'], port=msg['port']) == self.ports][0]
            #     response.state = msg['state']
            #     if msg['type'] == 'Proximity':
            #         self._position_change(response)
            #     elif msg['type'] == 'Lick':
            #         self._lick_port_activated(response)
            if msg is None or not self.callbacks:
                continue

            # Messages from the Nano Every sound controller don't refer to ports.
            if 'port' not in msg:
                print("Received:", msg)
                continue

            response = self.ports[
                Port(type=msg['type'], port=msg['port']) == self.ports
                ][0]

            response.state = msg['state']

            if msg['type'] == 'Proximity':
                self._position_change(response)
            elif msg['type'] == 'Lick':
                self._lick_port_activated(response)

    def _read_msg(self):
        """Reads a line from the serial buffer,
        decodes it and returns its contents as a dict."""
        now = time.time()
        if (now - self.timeout_timer) > 3:
            self.timeout_timer = time.time()
            return None
        elif self.ser.in_waiting == 0:  # Nothing received
            self.no_response = True
            return None
        incoming = self.ser.readline().decode("utf-8")
        resp = None
        self.no_response = False
        self.timeout_timer = time.time()
        try:
            resp = json.loads(incoming)
        except json.JSONDecodeError:
            print("Error decoding JSON message!")
        return resp

    def _write_msg(self, message=None):
        """Sends a JSON-formatted command to the serial interface."""
        try:
            json_msg = json.dumps(message)
            print("SENDING:", json_msg)
            # self.ser.write(json_msg.encode("utf-8"))
            self.ser.write((json_msg + "\n").encode("utf-8"))
        except TypeError:
            print("Unable to serialize message.")


@dataclass
class Message:
    type: str = datafield(compare=False, default='')
    port: str = datafield(compare=False, default='')
    duration: int = datafield(compare=False, default=0)
    # add the above lines for tone generation via arduino
    cmd: str = datafield(compare=False, default='')
    duty_cycle: int = datafield(compare=False, default=0)
    freq: int = datafield(compare=False, default=0)
    pulse_freq: int = datafield(compare=False, default=0)

    def dict(self):
        return self.__dict__
        return self.__dict__