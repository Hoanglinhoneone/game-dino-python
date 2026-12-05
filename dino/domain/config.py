"""Thông số luật chơi (pixel, pixel/frame, điểm). Không phụ thuộc thư viện nào.

Muốn cân bằng lại game chỉ cần sửa file này.
"""

# --- Khung chơi
SCREEN_WIDTH, SCREEN_HEIGHT = 600, 300

# --- Tốc độ (pixel / frame, game chạy 60 frame/giây)
SCROLL_SPEED = 6        # nền gần, vật cản, đồ nhặt chạy sang trái
FALL_SPEED = 7          # tốc độ nhảy/rơi của khủng long và vật bị hạ
CLOUD_SPEED = 0.3
BIRD_BOB_SPEED = 2
METEOR_VELOCITY = (-3, 1)

# --- Khủng long
DINO_X = 70
GROUND_Y = 190          # y khi đứng trên mặt đất
DUCK_Y = 210            # y khi cúi
JUMP_PEAK_Y = 60        # nhảy thường lên tới y này
DOUBLE_JUMP_PEAK_Y = 0  # nhảy đôi lên tới y này

# --- Cây xương rồng: (x ban đầu, x thì quay vòng, x quay vòng về)
TREE_Y = 200
TREE_LANE_A = (600, -1200, 600)
TREE_LANE_B = (1200, -600, 1200)
KNOCKED_OFF_Y = 600     # cây bị hạ rơi tới đây thì quay lại vòng sau
KNOCKED_RESET_X = -70

# --- Độ khó tăng dần (60 điểm = 1 giây)
WARMUP_SCORE = 500          # trước mốc này: tốc độ giữ nguyên, chỉ có cây
MAX_SPEED = 12              # trần tốc độ cuộn
MAX_SPEED_SCORE = 4000      # điểm chạm trần
UNLOCK_KUNAI_SCORE = 500
CRATE_SCARCE_SCORE = 2500   # từ đây hộp vũ khí thưa hơn
CRATE_RESPAWN_X_LATE = 1800
SAFE_GAP_X = 200            # phi tiêu / chim thấp không vào màn cách cây dưới khoảng này
SAFE_GAP_PUSH = 300         # nếu quá gần thì lùi ra sau thêm từng ấy
JUMP_FRAMES = 2 * ((GROUND_Y - JUMP_PEAK_Y) // FALL_SPEED + 1)  # một cú nhảy: 38 frame
JUMP_CLUSTER_X = 60         # hai vật bắt nhảy cách nhau dưới mức này: một cú nhảy qua cả hai
DUCK_FRAMES = 26            # một lần cúi kéo dài từng ấy frame (khớp sprites.DINO_DUCK)
REACTION_FRAMES = 12        # thời gian tối thiểu để người chơi kịp đổi tư thế

# Mỗi đợt: (từ điểm, (ít nhất, nhiều nhất) mỗi đợt, frame giữa 2 đợt, các lựa chọn)
BIRD_WAVES = (
    (500, (1, 1), 480, ("high",)),
    (1500, (1, 1), 300, ("high", "head")),
    (3000, (1, 2), 210, ("high", "head", "low")),
    (4000, (2, 2), 150, ("high", "head", "low")),
)
# Lựa chọn của thiên thạch = độ cao (y đỉnh) khi bay ngang cột của khủng long
METEOR_WAVES = (
    (1000, (1, 1), 600, (60,)),
    (2000, (1, 2), 360, (60, 20, 100)),
    (3000, (2, 2), 240, (60, 20, 100, -20, -60)),
    (4000, (2, 3), 150, (60, 20, 100, -20, -60)),
)

# --- Chim: 3 tầng bay
BIRD_SPAWN_X = SCREEN_WIDTH + 50
BIRD_LANE_Y = {"high": 70, "head": 150, "low": 200}  # head: phải cúi, low: phải nhảy
BIRD_MIN_Y, BIRD_MAX_Y = 0, 70                        # tầng high bay lượn trong khoảng này
BIRD_EXIT_X = -60

# --- Phi tiêu
KUNAI_START = (1200, 159)
KUNAI_RESPAWN_X = 1800
KUNAI_EXIT_X = -30
KUNAI_KNOCKED_RESET_X = -25

# --- Đồ nhặt: (x ban đầu, y ban đầu), (x thì quay vòng, x quay vòng về)
PICKUP_Y_RANGE = (50, 190)
COIN_START = (600, 150)
COIN_RESPAWN = (-600, 600)
ITEM_START = (1200, 150)
ITEM_RESPAWN = (-1200, 1200)
COLLECTED_X = -50       # nhặt xong thì đẩy ra khỏi màn hình

# --- Thiên thạch: bay chéo, tới cột khủng long sau METEOR_LEAD_FRAMES frame
METEOR_LEAD_FRAMES = 300
METEOR_OUT_X, METEOR_OUT_Y = -100, 350
METEOR_HITBOX_INSET = 0.2   # hitbox chỉ còn phần lõi, bỏ 20% viền lửa mỗi bên
METEOR_STAND_SAFE_Y = 89    # bay ngang ở độ cao lớn hơn thế này thì phải cúi
METEOR_JUMP_SAFE_Y = -40    # bay ngang cao hơn thế này thì nhảy thường không chạm
METEOR_SKY_Y = -60          # độ cao dự phòng khi đang có cây buộc phải nhảy

# --- Vật trang trí sát đất (không va chạm)
DECOR_START = (350, 250)
DECOR_EXIT_X, DECOR_RESET_X = -30, 600
DECOR_Y_RANGE = (240, 260)

# --- Mây: (x, y, x thì quay vòng)
CLOUDS = ((40, 20, -30), (200, 70, -30), (450, 30, -50))
CLOUD_RESET_X = 600

# --- Vũ khí
START_AMMO = 3
FIRE_POS = (125, 195)
GUN_START = (80, 200)
SANDAL_START = (110, 190)
