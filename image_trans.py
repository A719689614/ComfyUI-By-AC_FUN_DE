from .AC_FUN import AC_FUN
import torch
from .image_factory import pil2tensor, tensor2pil, recolor_image, transfer_rgb
from  PIL import Image,ImageFilter
import cv2
import numpy as np
import os

_HAAR_FACE = cv2.CascadeClassifier(
    os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
)

_MP_SOLUTIONS = False
_MP_TASKS = False
_mp = None
try:
    import mediapipe as _mp
    if hasattr(_mp, "solutions"):
        _MP_SOLUTIONS = True
    elif hasattr(_mp, "tasks") and hasattr(_mp.tasks, "vision"):
        _MP_TASKS = True
except Exception:
    pass

# def Hex_to_RGB(inhex) -> tuple:
#     rval = inhex[1:3]
#     gval = inhex[3:5]
#     bval = inhex[5:]
#     rgb = (int(rval, 16), int(gval, 16), int(bval, 16))
#     return tuple(rgb)


class picture_Trans(AC_FUN):
    math = ["vertical","horizontal"]
    boolean = ["flip","rotate","scale","None"]
    @classmethod
    def INPUT_TYPES(s):
        return {"required":
                {
                "image":("IMAGE",),
                "boolean":(s.boolean,),
                "math":(s.math,),
                "rotate":("INT",{"min":-360, "max":360, "step":1,"default":0}),
                "scale_percent":("INT",{"min":0, "max":100, "step":1,"default":1})
                }
                }
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "ac_trans"

    def ac_trans(self, image, math="vertical",boolean="None",rotate=0,scale_percent=0):
        pil = tensor2pil(image)
        image = pil
        if boolean == "flip":
            if math == "vertical":
                vertical_image = image.transpose(Image.FLIP_TOP_BOTTOM)
                return (pil2tensor(vertical_image),)
            if math == "horizontal":
                horizontal_image = image.transpose(Image.FLIP_LEFT_RIGHT)
                return (pil2tensor(horizontal_image),)
        
        if boolean == "None":
            return (image,)
        
        if boolean == "rotate":
            rotated_image = image.rotate(rotate)
            return (pil2tensor(rotated_image),)
        
        if boolean == "scale":
            scale_percent = 50 
            width = int(image.shape[1] * scale_percent / 100)
            height = int(image.shape[0] * scale_percent / 100)
            dim = (width, height)
            resized_image = cv2.resize(image, dim, interpolation=cv2.INTER_AREA)
            return (pil2tensor(resized_image),)
        


# 图像色阶调整
class Picture_Color_Grade(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {"required": {
            "image": ("IMAGE",), 
            "in_max": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            "in_min": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            "out_max": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            "out_min": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
                             }}
    

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "picture_color_grade"

    def picture_color_grade(self, image, in_max, in_min, out_max, out_min):
        image = tensor2pil(image)
        img_array = np.array(image)

        for channel in range(img_array.shape[2]):
            in_range = (in_max - in_min)
            out_range = (out_max - out_min)
            img_array[:, :, channel] = ((img_array[:, :, channel] - in_min) * out_range / in_range) + out_min

        adjusted_img = Image.fromarray(np.uint8(img_array))
        image = pil2tensor(adjusted_img)
        return(image,)
        

# 图像填黑白
class Picture_fill_color(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {"required": 
                {
                "image": ("IMAGE",)
                    }}


    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "picture_fill_color"

    def picture_fill_color(self, image):
        img = tensor2pil(image)
        if img.mode!= 'RGBA':
            img = img.convert('RGBA')
        new_img = Image.new('RGB', img.size, (255, 255, 255))
        pixels = new_img.load()
        for i in range(img.size[0]):
            for j in range(img.size[1]):
                r, g, b, a = img.getpixel((i, j))
                if a > 0:
                    pixels[i, j] = (0, 0, 0)
                else:
                    pixels[i, j] = (255, 255, 255)
        image = pil2tensor(new_img)
        return(image,)

# 图像填黑白(自定义)
class Picture_fill_color_Custom(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {"required": 
                {
                "image": ("IMAGE",),
                "background": ("STRING",{"forceInput": True}),
                "foreground": ("STRING",{"forceInput": True}),
                
                    }}


    RETURN_TYPES = ("IMAGE","STRING","STRING")
    RETURN_NAMES = ("IMAGE","BACKGROUND","FOREGROUND")
    FUNCTION = "picture_fill_color_custom"

    def picture_fill_color_custom(self, image, background, foreground):
        background = tuple(int(item) for item in background.split(','))
        foreground = tuple(int(item) for item in foreground.split(','))
        br, bg, bb = background[0], background[1], background[2]
        fr, fg, fb = foreground[0], foreground[1], foreground[2]
        img = tensor2pil(image)
        # 如果图像不是 RGBA 模式，转换为 RGBA 模式
        if img.mode!= 'RGBA':
            img = img.convert('RGBA')
        new_img = Image.new('RGB', img.size, (255, 255, 255))
        pixels = new_img.load()
        for i in range(img.size[0]):
            for j in range(img.size[1]):
                r, g, b, a = img.getpixel((i, j))
                if a > 0:
                    pixels[i, j] = (fr, fg, fb)
                else:
                    pixels[i, j] = (br, bg, bb)
        image = pil2tensor(new_img)
        preview_1 = br, bg, bb
        preview_2 = fr, fg, fb
        return (image,preview_1,preview_2)


# 颜色自定义
class AC_ColorPicker(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "r":("INT",{"default": 255, "min": 0, "max": 255,"step": 1}), 
                "g":("INT",{"default": 255, "min": 0, "max": 255,"step": 1}), 
                "b":("INT",{"default": 255, "min": 0, "max": 255,"step": 1}), 
            },
        }
    RETURN_TYPES = ("INT","INT","INT","STRING")
    RETURN_NAMES = ("r","g","b","rgb")
    FUNCTION = 'picker'
    def picker(self,r, g, b):
        r = r
        g = g 
        b = b
        rgb = f"{r},{g},{b}"
        return (r,g,b,rgb)   

# 图像锐化
class AC_ImageSharp(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
            "image": ("IMAGE",),
            "sharpness_factor": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            "radius": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            "threshold":("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
        }
        }
    
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = 'image_sharp'

    def image_sharp(self, image, sharpness_factor,radius,threshold):
        img = tensor2pil(image)
        sharpened_img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=sharpness_factor*100, threshold=threshold))
        image = pil2tensor(sharpened_img)
        return(image,)
    
# 图像像素化
class AC_Image_pixel(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
            "image": ("IMAGE",),
            "pixel_size": ("INT", {"default": 0, "min": 0, "max": 9999, "step": 1}),
           
        }
        }
    
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = 'image_pixel'

    def image_pixel(self, image, pixel_size):
        img = tensor2pil(image)
        width, height = img.size
        new_width = width // pixel_size
        new_height = height // pixel_size
        resized_img = img.resize((new_width, new_height), Image.NEAREST)
        pixelated_img = resized_img.resize((width, height), Image.NEAREST)
        image = pil2tensor(pixelated_img)
        return(image,)

# 径向模糊简易
class AC_Image_blur_Simple(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
            "image": ("IMAGE",),
            "strength": ("INT", {"default": 0, "min": 0, "max": 9999, "step": 1}),
           
        }
        }
    
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = 'image_blur_simple'

    def image_blur_simple(self, image, strength):
        img = tensor2pil(image)
        if img.mode!= 'RGBA':
            img = img.convert('RGBA')
        width, height = img.size
        blurred_img = Image.new('RGBA', (width, height))
        for x in range(width):
            for y in range(height):
                total_r, total_g, total_b, total_a = 0, 0, 0, 0
                count = 0
                for i in range(-strength, strength + 1):
                    for j in range(-strength, strength + 1):
                        new_x = x + i
                        new_y = y + j
                        if 0 <= new_x < width and 0 <= new_y < height:
                            r, g, b, a = img.getpixel((new_x, new_y))
                            total_r += r
                            total_g += g
                            total_b += b
                            total_a += a
                            count += 1
                if count > 0:
                    blurred_img.putpixel((x, y), (total_r // count, total_g // count, total_b // count, total_a // count))
 
        image = pil2tensor(blurred_img)
        return(image,)

class AC_ColorTransferRange(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "rgb": ("STRING", {"default": "100,120,200"}),
                "spread": ("INT", {"default": 20, "min": 1, "max": 60, "step": 1}),
            }
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = 'get_color_range'

    def get_color_range(self, rgb, spread):
        try:
            color_range = transfer_rgb(rgb, spread)
            return (f"{color_range[0]},{color_range[1]}",)
        except Exception as e:
            print(f"[AC_ColorTransferRange] error: {e}")
            return ("198,248",)

def _parse_tuple(text, expected_len):
    text = text.strip().strip("()[]{}")
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != expected_len:
        raise ValueError(f"Expected {expected_len} values, got {len(parts)}: {text}")
    return tuple(int(float(p)) for p in parts)

class Ac_ImageColorTransfer(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "image": ("IMAGE",),
                "color_range": ("STRING", {"default": "198,248"}),
                "target_rgb": ("STRING", {"default": "98,100,80"}),
                "shadow_strength": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 3.0, "step": 0.05}),
                "dominance_threshold": ("FLOAT", {"default": 0.035, "min": 0.0, "max": 0.5, "step": 0.005}),
                "saturation_threshold": ("FLOAT", {"default": 0.075, "min": 0.0, "max": 0.5, "step": 0.005}),
                "max_filter_size": ("INT", {"default": 3, "min": 1, "max": 11, "step": 2}),
                "blur_radius": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 5.0, "step": 0.1}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = 'imagecolortransfer'

    def imagecolortransfer(self, image, color_range, target_rgb,
                           shadow_strength, dominance_threshold,
                           saturation_threshold, max_filter_size, blur_radius):
        color_range = _parse_tuple(color_range, 2)
        target_rgb = _parse_tuple(target_rgb, 3)

        batches = []
        for i in range(image.shape[0]):
            pil_img = tensor2pil(image[i:i+1])
            arr = np.asarray(pil_img.convert("RGB"))
            result_arr = recolor_image(
                arr,
                color_range=color_range,
                target_rgb=target_rgb,
                shadow_strength=shadow_strength,
                dominance_threshold=dominance_threshold,
                saturation_threshold=saturation_threshold,
                max_filter_size=max_filter_size,
                blur_radius=blur_radius,
            )
            batches.append(pil2tensor(Image.fromarray(result_arr, "RGB")))

        return (torch.cat(batches, dim=0),)

# RGB 转换
class AC_RGBTransfer(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "r": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
                "g": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
                "b": ("INT", {"default": 0, "min": 0, "max": 255, "step": 1}),
            }
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = 'rgb_transfer'

    def rgb_transfer(self, r, g, b):
        result = f"{r},{g},{b}"
        return (result,)

# 16进制转换RGB
class AC_HEXTransfer(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "hex": ("STRING", {"default": "#FF0000"}),
            }
        }
    
    RETURN_TYPES = ("STRING",)
    FUNCTION = 'hex_transfer'
    
    def hex_transfer(self, hex):
        try:
            h = hex.strip().lstrip("#").strip().lower()
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            if len(h) != 6:
                raise ValueError(f"Invalid hex length: {hex}")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return (f"{r},{g},{b}",)
        except Exception:
            return ("0,0,0",)

# 通过HEX颜色生成图像
class AC_RGBToImage(AC_FUN):
    @classmethod
    def INPUT_TYPES(self):
        return {
            "required": {
                "hex": ("STRING", {"default": "#FF0000"}),
                "width": ("INT", {"default": 512, "min": 1, "max": 8192, "step": 1}),
                "height": ("INT", {"default": 512, "min": 1, "max": 8192, "step": 1}),
            }
        }
    
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = 'rgb_to_image'
    
    def rgb_to_image(self, hex, width, height):
        try:
            h = hex.strip().lstrip("#").strip().lower()
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            if len(h) != 6:
                raise ValueError(f"Invalid hex length: {hex}")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        except Exception as e:
            print(f"[AC_RGBToImage] invalid hex '{hex}', fallback to white. error: {e}")
            r, g, b = 255, 255, 255
        image = Image.new("RGB", (width, height), (r, g, b))
        return (pil2tensor(image),)


class AC_PersonHeadCrop(AC_FUN):
    methods = ["auto", "mediapipe", "haar"]

    @classmethod
    def INPUT_TYPES(s):
        return {"required": {
            "image": ("IMAGE",),
            "method": (s.methods,),
            "mp_model_selection": ("INT", {"default": 1, "min": 0, "max": 1, "step": 1}),
            "mp_min_confidence": ("FLOAT", {"default": 0.5, "min": 0.1, "max": 1.0, "step": 0.05}),
            "haar_scale_factor": ("FLOAT", {"default": 1.1, "min": 1.0, "max": 3.0, "step": 0.05}),
            "haar_min_neighbors": ("INT", {"default": 5, "min": 1, "max": 20, "step": 1}),
            "haar_min_face_size": ("INT", {"default": 50, "min": 10, "max": 500, "step": 5}),
            "expand_top": ("FLOAT", {"default": 1.2, "min": 0.0, "max": 5.0, "step": 0.1}),
            "expand_side": ("FLOAT", {"default": 1.2, "min": 0.0, "max": 5.0, "step": 0.1}),
            "expand_bottom": ("FLOAT", {"default": 1.2, "min": 0.0, "max": 5.0, "step": 0.1}),
        }}

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "crop_head"

    def _detect_mediapipe(self, cv_img, h, w, mp_model_selection, mp_min_confidence):
        if _MP_SOLUTIONS:
            mp_face_detection = _mp.solutions.face_detection
            with mp_face_detection.FaceDetection(
                model_selection=mp_model_selection,
                min_detection_confidence=mp_min_confidence,
            ) as detector:
                rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
                result = detector.process(rgb_img)
                if not result.detections:
                    return None
                det = sorted(result.detections, key=lambda d: d.score[0], reverse=True)[0]
                bbox = det.location_data.relative_bounding_box
                x1 = int(bbox.xmin * w)
                y1 = int(bbox.ymin * h)
                bw = int(bbox.width * w)
                bh = int(bbox.height * h)
                return (x1, y1, bw, bh)

        if _MP_TASKS:
            model_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
            os.makedirs(model_dir, exist_ok=True)
            model_path = os.path.join(model_dir, "face_detector.task")
            if not os.path.exists(model_path):
                try:
                    import urllib.request
                    url = "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/face_detector.task"
                    urllib.request.urlretrieve(url, model_path)
                except Exception:
                    return None
            try:
                bo = _mp.tasks.BaseOptions(model_asset_path=model_path)
                fdo = _mp.tasks.vision.FaceDetectorOptions(
                    base_options=bo,
                    running_mode=_mp.tasks.vision.RunningMode.IMAGE,
                    min_detection_confidence=mp_min_confidence,
                )
                detector = _mp.tasks.vision.FaceDetector.create_from_options(fdo)
                rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
                mp_img = _mp.Image(image_format=_mp.ImageFormat.SRGB, data=rgb_img)
                result = detector.detect(mp_img)
                detector.close()
                if not result.detections:
                    return None
                det = sorted(result.detections, key=lambda d: d.categories[0].score, reverse=True)[0]
                bb = det.bounding_box
                return (bb.origin_x, bb.origin_y, bb.width, bb.height)
            except Exception as e:
                print(f"[AC_PersonHeadCrop] mediapipe tasks detect err: {e}")
                return None

        return None

    def _detect_haar(self, cv_img, haar_scale_factor, haar_min_neighbors, haar_min_face_size):
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        faces = _HAAR_FACE.detectMultiScale(
            gray,
            scaleFactor=haar_scale_factor,
            minNeighbors=haar_min_neighbors,
            minSize=(haar_min_face_size, haar_min_face_size),
        )
        if len(faces) == 0:
            return None
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        fx, fy, fw, fh = faces[0]
        return (int(fx), int(fy), int(fw), int(fh))

    def crop_head(self, image, method, mp_model_selection, mp_min_confidence,
                  haar_scale_factor, haar_min_neighbors, haar_min_face_size,
                  expand_top, expand_side, expand_bottom):
        batches = []
        for i in range(image.shape[0]):
            pil_img = tensor2pil(image[i:i+1])
            cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            h, w = cv_img.shape[:2]

            bbox = None
            used = method

            if method == "auto":
                if _MP_SOLUTIONS or _MP_TASKS:
                    bbox = self._detect_mediapipe(cv_img, h, w, mp_model_selection, mp_min_confidence)
                    used = "mediapipe" if bbox is not None else "haar"
                if bbox is None:
                    bbox = self._detect_haar(cv_img, haar_scale_factor, haar_min_neighbors, haar_min_face_size)
            elif method == "mediapipe":
                bbox = self._detect_mediapipe(cv_img, h, w, mp_model_selection, mp_min_confidence)
                if bbox is None:
                    bbox = self._detect_haar(cv_img, haar_scale_factor, haar_min_neighbors, haar_min_face_size)
                    used = "haar(fallback)"
            else:
                bbox = self._detect_haar(cv_img, haar_scale_factor, haar_min_neighbors, haar_min_face_size)

            if bbox is None:
                # print(f"[AC_PersonHeadCrop] no face detected ({used}), returning original image")
                batches.append(image[i:i+1])
                continue

            fx, fy, fw, fh = bbox
            x1 = max(0, int(fx - fw * expand_side))
            y1 = max(0, int(fy - fh * expand_top))
            x2 = min(w, int(fx + fw + fw * expand_side))
            y2 = min(h, int(fy + fh + fh * expand_bottom))

            crop_img = cv_img[y1:y2, x1:x2]
            crop_rgb = cv2.cvtColor(crop_img, cv2.COLOR_BGR2RGB)
            crop_pil = Image.fromarray(crop_rgb)
            batches.append(pil2tensor(crop_pil))

        return (torch.cat(batches, dim=0),)


class AC_StepImage(AC_FUN):
    mode = ["crop_bottom", "y_only_stretch", "proportion_stretch"]
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {
            "image": ("IMAGE",),
            "step": ("INT", {"default": 12, "min": 1, "max": 512, "step": 1}),
            "count": ("INT", {"default": 5, "min": 1, "max": 20, "step": 1}),
            "base_height": ("INT", {"default": 1024, "min": 1, "max": 8192, "step": 1}),
            "mode": (s.mode,),
        }}

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "step_image"

    def step_image(self, image, step=12, count=5, base_height=1024, mode="crop_bottom"):
        pil = tensor2pil(image).convert("RGB")
        src_w, src_h = pil.size

        if mode == "crop_bottom":
            images = []
            for i in range(count):
                cut = min(i * step, src_h - 1)
                crop_h = src_h - cut
                cropped = pil.crop((0, 0, src_w, crop_h))
                images.append(cropped)

            total_width = src_w * count
            canvas = Image.new("RGB", (total_width, base_height), (255, 255, 255))

            x = 0
            for img in images:
                y = base_height - img.height
                canvas.paste(img, (x, y))
                x += src_w
        else:
            images = []
            col_widths = []
            for i in range(count):
                h = base_height + i * step
                if mode == "proportion_stretch":
                    w = int(round(src_w * h / src_h))
                else:
                    w = src_w
                resized = pil.resize((w, h), Image.LANCZOS)
                images.append(resized)
                col_widths.append(w)

            total_width = sum(col_widths)
            max_height = max(img.height for img in images)
            canvas = Image.new("RGB", (total_width, max_height), (255, 255, 255))

            x = 0
            for img in images:
                y = max_height - img.height
                canvas.paste(img, (x, y))
                x += img.width

        return (pil2tensor(canvas),)


class AC_SoftImage(AC_FUN):
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {
            "image": ("IMAGE",),
            "mask": ("MASK",),
            "soft": ("INT", {"default": 3, "min": 1, "max": 20, "step": 1}),
            "direction": (["inward", "outward", "both"],),
        }}
    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "soft_image"

    def soft_image(self, image, mask, soft=3, direction="inward"):
        pil = tensor2pil(image).convert("RGB")
        rgb = np.array(pil).astype(np.float32) / 255.0

        alpha = mask.cpu().numpy().squeeze() * 255.0
        alpha = np.clip(alpha, 0, 255).astype(np.uint8)

        k = max(1, int(soft))
        if direction in ("inward", "outward"):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
            if direction == "inward":
                alpha = cv2.erode(alpha, kernel, iterations=1)
            else:
                alpha = cv2.dilate(alpha, kernel, iterations=1)

        if soft > 0:
            alpha = cv2.GaussianBlur(alpha, (0, 0), sigmaX=float(soft) * 0.8)

        alpha_f = alpha.astype(np.float32) / 255.0
        rgba = np.dstack([rgb, alpha_f[..., None]])
        out = torch.from_numpy(np.clip(rgba, 0, 1).astype(np.float32)).unsqueeze(0)
        return (out,)


if __name__ == '__main__':
    pass