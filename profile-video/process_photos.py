# Enhances the selected photos into a "business portrait" look:
# person segmentation -> blurred/darkened background, graded subject, sharpening, vignette, 1080x1920 crop.
import sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from rembg import remove, new_session
SRC = sys.argv[1]; OUT = sys.argv[2]
sess = new_session('u2net_human_seg')
W, H = 1080, 1920
solo = {'01':'14fef043-image.webp','02':'eb63e1b9-image.jpg','03':'c87055b2-image.jpg',
        '04':'95fc3651-image.jpg','05':'f990bf41-image.jpg','06':'d6c3b6d0-image.jpg'}
group = {'g1':'e1b5dba9-image.jpg','g2':'a97bf631-image.jpg','g3':'51adc75b-image.jpg'}

def grade(im, warm=1.0):
    a = np.asarray(im).astype(np.float32)/255
    a = np.clip((a-0.5)*1.12+0.5, 0, 1)                     # contrast
    sh = 1-np.clip(a.mean(2, keepdims=True)*2, 0, 1)          # shadows -> teal
    hi = np.clip(a.mean(2, keepdims=True)*2-1, 0, 1)          # highlights -> warm
    a = a + sh*np.array([-0.02, 0.01, 0.03]) + hi*np.array([0.03, 0.01, -0.03])*warm
    return Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8))

def vignette(im, strength=0.45):
    w, h = im.size; y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x-w/2)/(w/2))**2 + ((y-h/2)/(h/2))**2)/1.25
    m = 1 - strength*np.clip(d, 0, 1)**2
    return Image.fromarray((np.asarray(im).astype(np.float32)*m[..., None]).clip(0, 255).astype(np.uint8))

for k, f in solo.items():
    im = Image.open(f'{SRC}/{f}').convert('RGB')
    if im.width > 1200: im = im.resize((1200, int(im.height*1200/im.width)), Image.LANCZOS)
    mask = remove(im, session=sess, only_mask=True).convert('L')
    m = np.asarray(mask)
    ys, xs = np.where(m > 128)
    cx = xs.mean()
    # crop to 9:16 around the person
    ph = ys.max()-ys.min()
    ch = int(min(im.height, ph/0.8, im.width*16/9)); cw = int(ch*9/16)
    top = int(np.clip(ys.min() - 0.12*ch, 0, im.height-ch))
    left = int(np.clip(cx - cw/2, 0, im.width-cw))
    box = (left, top, left+cw, top+ch)
    im, mask = im.crop(box).resize((W, H), Image.LANCZOS), mask.crop(box).resize((W, H), Image.LANCZOS)
    # background: blur + slightly darker/desaturated
    # blur only the background (normalized blur) so the person doesn't leave a dark halo
    hole = mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))
    keep = 1 - np.asarray(hole, np.float32)[..., None]/255
    num = Image.fromarray((np.asarray(im, np.float32)*keep).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
    den = Image.fromarray((keep[..., 0]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
    nb = np.asarray(num, np.float32)/np.maximum(np.asarray(den, np.float32)[..., None]/255, 0.02)
    far = im.filter(ImageFilter.GaussianBlur(40))
    wfar = np.clip(1-np.asarray(den, np.float32)[..., None]/255*3, 0, 1)
    bg = Image.fromarray(np.clip(nb*(1-wfar)+np.asarray(far, np.float32)*wfar, 0, 255).astype(np.uint8))
    bg = ImageEnhance.Color(bg).enhance(0.85); bg = ImageEnhance.Brightness(bg).enhance(0.82)
    # subject: auto-exposure lift, sharpen
    fg = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=120, threshold=2))
    fg = ImageEnhance.Brightness(fg).enhance(1.05); fg = ImageEnhance.Color(fg).enhance(1.05)
    soft = mask.filter(ImageFilter.GaussianBlur(3))
    out = Image.composite(fg, bg, soft)
    if k == '01': out = ImageEnhance.Brightness(out).enhance(0.9)   # overexposed original
    out = vignette(grade(out))
    out.save(f'{OUT}/{k}.jpg', quality=92)
    print('done', k)

for k, f in group.items():
    im = Image.open(f'{SRC}/{f}').convert('RGB')
    im = grade(im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=80, threshold=2)), warm=0.6)
    vignette(im, 0.3).save(f'{OUT}/{k}.jpg', quality=92)
    print('done', k)
