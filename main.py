import cv2
import numpy as np
from os import path

from paint_mask import MaskPainter
from move_mask import MaskMover
from poisson_image_editing import poisson_edit
from poisson_texture_aware import edge_aware_filter

def main():
    # config paths
    source_path = 'data/source.png' 
    target_path = 'data/target.png'
    
    # folder to save results
    save_dir = path.dirname(source_path)

    # 1. read images
    source = cv2.imread(source_path)
    target = cv2.imread(target_path)
    
    if source is None or target is None:
        print(f"Error: Could not load images at {source_path} or {target_path}")
        return

    # 2. draw mask on source image
    # use mouse to draw the object region
    # press 's' to save the mask
    print('Please draw the mask on the source image...')
    mp = MaskPainter(source_path)
    mask_file = mp.paint_mask() 

    # 3. move the mask to target image
    # use mouse to move the mask to desired position
    # press 's' to save the new mask position
    print('Please move the mask to the target image...')
    mm = MaskMover(target_path, mask_file)
    offset_x, offset_y, target_mask_path = mm.move_mask()
    
    # read the moved mask
    target_mask = cv2.imread(target_mask_path, cv2.IMREAD_GRAYSCALE)
    offset = (offset_x, offset_y)

    # 4. perform traditional Poisson image editing
    print('Processing Traditional Poisson Editing...')
    res_traditional = poisson_edit(source.copy(), target.copy(), target_mask.copy(), offset)
    cv2.imwrite(path.join(save_dir, 'result_traditional.png'), res_traditional)

    # 5. perform texture-aware Poisson image editing
    print('Processing Texture-Aware Poisson Editing...')
    # 5.1. create smoothed target image T-tilde
    target_smoothed = edge_aware_filter(target)
    
    # 5.2. mixed Poisson editing to get intermediate result C
    res_intermediate = poisson_edit(source.copy(), target_smoothed.copy(), target_mask.copy(), offset)
    
    # 5.3. detail transfer to get final texture-aware result
    t_f = target.astype(np.float32)
    ts_f = target_smoothed.astype(np.float32)
    c_f = res_intermediate.astype(np.float32)
    
    # equation: Result = C + (Target - Target_smoothed)
    res_texture_aware = np.clip(c_f + (t_f - ts_f), 0, 255).astype(np.uint8)
    cv2.imwrite(path.join(save_dir, 'result_texture_aware.png'), res_texture_aware)

    print(f'Completed! Results saved to directory: {save_dir}')

if __name__ == '__main__':
    main()