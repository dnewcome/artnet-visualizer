import socket
import struct
import pygame
import numpy as np

# Configuration
PANEL_WIDTH = 64
PANEL_HEIGHT = 64
ARTNET_PORT = 6454
UNIVERSE_START = 0
PIXEL_SIZE = 8  # Size of each LED pixel on screen

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((PANEL_WIDTH * PIXEL_SIZE, PANEL_HEIGHT * PIXEL_SIZE))
pygame.display.set_caption("Art-Net LED Panel Visualizer")

# Create socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('0.0.0.0', ARTNET_PORT))
sock.setblocking(False)

# Buffer for LED data - using a flat array first
total_pixels = PANEL_WIDTH * PANEL_HEIGHT
led_data = {}  # Dictionary to store data by universe

def parse_artnet_packet(data):
    """Parse Art-Net packet and return universe and DMX data"""
    if len(data) < 18:
        return None, None
    
    # Check Art-Net header
    if data[:8] != b'Art-Net\x00':
        return None, None
    
    # Get OpCode
    opcode = struct.unpack('<H', data[8:10])[0]
    if opcode != 0x5000:  # OpDmx
        return None, None
    
    # Get universe
    universe = struct.unpack('<H', data[14:16])[0]
    
    # Get data length
    length = struct.unpack('>H', data[16:18])[0]
    
    # Get DMX data
    dmx_data = list(data[18:18+length])
    
    return universe, dmx_data

def build_frame():
    """Build a complete frame from all received universes"""
    # Sort universes
    sorted_universes = sorted(led_data.keys())
    
    if not sorted_universes:
        return np.zeros((PANEL_HEIGHT, PANEL_WIDTH, 3), dtype=np.uint8)
    
    # Concatenate all DMX data in order
    all_dmx = []
    for universe in sorted_universes:
        all_dmx.extend(led_data[universe])
    
    # Convert to numpy array
    led_buffer = np.zeros((PANEL_HEIGHT, PANEL_WIDTH, 3), dtype=np.uint8)
    
    # Map DMX channels to pixels
    # Each pixel = 3 channels (RGB)
    for i in range(0, min(len(all_dmx), total_pixels * 3), 3):
        pixel_index = i // 3
        
        if pixel_index >= total_pixels:
            break
        
        # Convert linear index to 2D coordinates
        y = pixel_index // PANEL_WIDTH
        x = pixel_index % PANEL_WIDTH
        
        if y < PANEL_HEIGHT and x < PANEL_WIDTH:
            led_buffer[y, x, 0] = all_dmx[i]      # R
            led_buffer[y, x, 1] = all_dmx[i + 1]  # G
            led_buffer[y, x, 2] = all_dmx[i + 2]  # B
    
    return led_buffer

def draw_leds(led_buffer):
    """Draw the LED buffer to screen"""
    for y in range(PANEL_HEIGHT):
        for x in range(PANEL_WIDTH):
            color = tuple(led_buffer[y, x])
            rect = pygame.Rect(
                x * PIXEL_SIZE,
                y * PIXEL_SIZE,
                PIXEL_SIZE - 1,  # -1 for gap between LEDs
                PIXEL_SIZE - 1
            )
            pygame.draw.rect(screen, color, rect)
    
    # Draw some debug info
    font = pygame.font.Font(None, 24)
    universes_text = f"Universes: {len(led_data)}"
    text_surface = font.render(universes_text, True, (255, 255, 255))
    screen.blit(text_surface, (5, 5))

# Main loop
running = True
clock = pygame.time.Clock()

print("Art-Net LED Panel Visualizer")
print(f"Listening on port {ARTNET_PORT}")
print(f"Panel size: {PANEL_WIDTH}x{PANEL_HEIGHT}")
print("Waiting for data...")

frame_count = 0
last_universe_count = 0

while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_c:
                # Clear buffer
                led_data.clear()
                print("Buffer cleared")
            elif event.key == pygame.K_d:
                # Debug info
                print(f"\nDebug Info:")
                print(f"Universes received: {sorted(led_data.keys())}")
                for u in sorted(led_data.keys())[:3]:
                    print(f"  Universe {u}: {len(led_data[u])} channels, first 12: {led_data[u][:12]}")
    
    # Receive Art-Net packets
    packets_received = 0
    try:
        while True:  # Process all available packets
            data, addr = sock.recvfrom(1024)
            universe, dmx_data = parse_artnet_packet(data)
            
            if universe is not None and dmx_data is not None:
                led_data[universe] = dmx_data
                packets_received += 1
    except BlockingIOError:
        pass  # No more packets available
    
    # Build and draw frame
    if led_data:
        led_buffer = build_frame()
        screen.fill((0, 0, 0))
        draw_leds(led_buffer)
        pygame.display.flip()
    
    # Show status
    if packets_received > 0:
        frame_count += 1
        if len(led_data) != last_universe_count:
            print(f"Receiving {len(led_data)} universes")
            last_universe_count = len(led_data)
    
    clock.tick(60)  # 60 FPS

pygame.quit()
sock.close()
print("Visualizer closed")