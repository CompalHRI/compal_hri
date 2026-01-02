import time
import spidev

NUM_SPI = 2

class LightController():
    def __init__(self):
        # Light matrix param 
        self.matrix_rows = 8
        self.matrix_cols = 8
        self.matrix_length = self.matrix_rows * self.matrix_cols
        # LED strip param
        self.strip_length = 5

        self.spi_list = []
        self.initSPI()
    
    def initSPI(self):
        for i in range(NUM_SPI):
            spi = spidev.SpiDev()
            spi.open(i, 0) # /dev/spidev{i}
            spi.max_speed_hz = 2400000
            self.spi_list.append(spi)
    
    def ws2812_encode(self, colors):
        """Convert list of (r,g,b) into SPI bytes for WS2812 timing."""
        encoded = []
        for r, g, b in colors:
            # WS2812 uses GRB order
            for val in (g, r, b):
                for bit in range(8)[::-1]:
                    # 1 -> 110, 0 -> 100
                    encoded.append(0b110 if (val & (1 << bit)) else 0b100)
        return encoded
    
    def enable_LED_strip(self):
        colors = [
                (255, 0, 0),   # red
                (0, 255, 0),   # green
                (0, 0, 255),   # blue
                (255, 255, 0), # yellow
                (0, 255, 255)  # cyan
            ]
        self.spi_list[0].xfer2(self.ws2812_encode(colors))

    def enable_light_matrix(self):
        colors = []
        for i in range(self.matrix_length):
            # alternate white / off
            if (i % 2) == 0:
                colors.append((255, 255, 255))  # white
            else:
                colors.append((0, 0, 0))        # off
        self.spi_list[1].xfer2(self.ws2812_encode(colors))
    
    def disable_light_matrix(self):
        self.spi_list[1].xfer2(self.ws2812_encode([(0, 0, 0)] * self.matrix_length))

    def disable_LED_strip(self):
        self.spi_list[0].xfer2(self.ws2812_encode([(0, 0, 0)] * self.strip_length))

def main():
    light_controller = LightController()

    try:
        while True:
            light_controller.enable_LED_strip()
            light_controller.enable_light_matrix()

            time.sleep(1)

            light_controller.disable_LED_strip()
            light_controller.disable_light_matrix()
            time.sleep(1)

    except KeyboardInterrupt:
        light_controller.disable_LED_strip()
        light_controller.disable_light_matrix()

if __name__ == '__main__':
    main()
