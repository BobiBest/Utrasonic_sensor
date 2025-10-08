#!/usr/bin/env python3
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range

# RPi.GPIO ist unter Desktop-ROS meist verfügbar; notfalls gpiozero/pigpio nutzen.
import RPi.GPIO as GPIO

class HCSR04Node(Node):
    def __init__(self):
        super().__init__('hc_sr04')
        # Parameter
        self.declare_parameters('', [
            ('trig_pin', 23),
            ('echo_pin', 24),
            ('rate_hz', 10.0),
            ('min_range', 0.02),    # 2 cm
            ('max_range', 4.0),     # 4 m
            ('field_of_view', 0.26) # ~15° ≈ 0.26 rad
        ])
        self.trig_pin = int(self.get_parameter('trig_pin').value)
        self.echo_pin = int(self.get_parameter('echo_pin').value)
        self.rate_hz = float(self.get_parameter('rate_hz').value)
        self.min_range = float(self.get_parameter('min_range').value)
        self.max_range = float(self.get_parameter('max_range').value)
        self.fov = float(self.get_parameter('field_of_view').value)

        # GPIO init
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.trig_pin, GPIO.OUT)
        GPIO.setup(self.echo_pin, GPIO.IN)
        GPIO.output(self.trig_pin, False)

        # Publisher
        self.pub = self.create_publisher(Range, 'ultrasonic', 10)
        self.timer = self.create_timer(1.0 / self.rate_hz, self.measure_and_publish)

        self.get_logger().info(
            f"HC-SR04 gestartet (TRIG={self.trig_pin}, ECHO={self.echo_pin}, {self.rate_hz} Hz)")

    def measure_and_publish(self):
        # Trigger 10 µs
        GPIO.output(self.trig_pin, True)
        time.sleep(10e-6)
        GPIO.output(self.trig_pin, False)

        # Echo messen (mit einfachen Timeouts, um Hänger zu vermeiden)
        timeout = 0.03  # 30 ms pro Phase
        start_wait = time.time()
        while GPIO.input(self.echo_pin) == 0:
            if time.time() - start_wait > timeout:
                self.get_logger().warn('Echo start timeout')
                return
        pulse_start = time.time()

        while GPIO.input(self.echo_pin) == 1:
            if time.time() - pulse_start > timeout:
                self.get_logger().warn('Echo end timeout')
                return
        pulse_end = time.time()

        duration = pulse_end - pulse_start
        # Schallgeschwindigkeit ~343 m/s (bei 20°C)
        distance_m = (duration * 343.0) / 2.0

        msg = Range()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'ultrasonic_link'
        msg.radiation_type = Range.ULTRASOUND
        msg.field_of_view = self.fov
        msg.min_range = self.min_range
        msg.max_range = self.max_range
        # Clamp in gültigen Bereich (NaN wäre unschön für viele Konsumenten)
        if distance_m < self.min_range or distance_m > self.max_range:
            # Außerhalb des Bereichs → auf max kappen (oder None publizieren)
            distance_m = float('inf')  # besser: Infinity signalisiert "kein gültiges Echo"
        msg.range = distance_m

        self.pub.publish(msg)

    def destroy_node(self):
        super().destroy_node()
        GPIO.cleanup()

def main():
    rclpy.init()
    node = HCSR04Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
