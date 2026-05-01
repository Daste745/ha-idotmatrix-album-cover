DOMAIN = "idotmatrix_album_cover"

# Configuration option IDs
# ========================
CONF_MEDIA_PLAYER = "media_player"
CONF_ATTR = "attribute"
CONF_OUT_FILE = "out_file"
CONF_CROP_MODE = "crop_mode"
CONF_TRIGGER_MODE = "trigger_mode"
CONF_UPDATE_ON = "update_on"
# Image processing
CONF_BRIGHTNESS = "brightness"
CONF_CONTRAST = "contrast"
CONF_GAMMA = "gamma"
CONF_SATURATION = "saturation"
CONF_SHARPNESS = "sharpness"
CONF_POSTERIZE_BITS = "posterize_bits"

# Enum choices
# ============
ATTR_CHOICES = ["entity_picture_local", "entity_picture"]
CROP_CHOICES = ["center_crop", "fit"]
TRIGGER_CHOICES = ["media_content_id", "any"]
UPDATE_ON_CHOICES = ["album", "track", "always"]

# Configuration option defaults
# =============================
DEFAULT_ATTR = "entity_picture_local"
DEFAULT_OUT_FILE = "www/idotmatrix/now_playing.png"
DEFAULT_CROP_MODE = "center_crop"  # center_crop | fit
DEFAULT_TRIGGER_MODE = "media_content_id"  # media_content_id | any
DEFAULT_UPDATE_ON = "album"
# Image processing
DEFAULT_BRIGHTNESS = 1.0  # 0.2 .. 2.0
DEFAULT_CONTRAST = 1.0  # 0.2 .. 3.0
DEFAULT_GAMMA = 1.0  # 0.4 .. 2.5
DEFAULT_SATURATION = 1.0  # 0.0 .. 3.0
DEFAULT_SHARPNESS = 1.0  # 0.0 .. 3.0
DEFAULT_POSTERIZE_BITS = 0  # 2 .. 8
