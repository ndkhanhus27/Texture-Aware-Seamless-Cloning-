import numpy as np
import cv2
import scipy.sparse
from scipy.sparse.linalg import spsolve
from os import path

def laplacian_matrix(n, m):
    # create the Poisson matrix
    mat_D = scipy.sparse.lil_matrix((m, m))
    mat_D.setdiag(-1, -1)
    mat_D.setdiag(4)
    mat_D.setdiag(-1, 1)
    mat_A = scipy.sparse.block_diag([mat_D] * n).tolil()
    mat_A.setdiag(-1, 1*m)
    mat_A.setdiag(-1, -1*m)
    return mat_A

def poisson_edit(source, target, mask, offset):
    y_max, x_max = target.shape[:-1]
    y_min, x_min = 0, 0
    x_range, y_range = x_max, y_max
        
    M = np.float32([[1, 0, offset[0]], [0, 1, offset[1]]])
    source = cv2.warpAffine(source, M, (x_range, y_range))
        
    mask[mask != 0] = 1
    mat_A = laplacian_matrix(y_range, x_range)
    laplacian = mat_A.tocsc()

    # Modify mat_A for pixels outside the mask
    for y in range(1, y_range - 1):
        for x in range(1, x_range - 1):
            if mask[y, x] == 0:
                k = x + y * x_range
                mat_A[k, k] = 1
                mat_A[k, k + 1] = mat_A[k, k - 1] = 0
                mat_A[k, k + x_range] = mat_A[k, k - x_range] = 0

    mat_A = mat_A.tocsc()
    mask_flat = mask.flatten()
    
    for channel in range(source.shape[2]):
        source_flat = source[:, :, channel].flatten()
        target_flat = target[:, :, channel].flatten()
        
        # Compute b = Δg
        mat_b = laplacian.dot(source_flat)
        # Set b for pixels outside the mask
        mat_b[mask_flat == 0] = target_flat[mask_flat == 0]
        
        x = spsolve(mat_A, mat_b)
        x = np.clip(x, 0, 255).astype('uint8')
        target[:, :, channel] = x.reshape((y_range, x_range))

    return target

def edge_aware_filter(img):
    # edge-aware filter using OpenCV's edgePreservingFilter
    return cv2.edgePreservingFilter(img, flags=1, sigma_s=60, sigma_r=0.4)

def main():
    # configure paths
    scr_dir = 'figs/example1' 
    src_path = path.join(scr_dir, "source1.jpg")
    tgt_path = path.join(scr_dir, "target1.jpg")
    msk_path = path.join(scr_dir, "mask1.png")
    
    # read images
    source = cv2.imread(src_path)
    target = cv2.imread(tgt_path)
    mask = cv2.imread(msk_path, cv2.IMREAD_GRAYSCALE)
    offset = (0, 66)

    if source is None or target is None:
        print("Error: Could not load source or target image.")
        return

    print("Starting Texture-Aware Poisson Image Editing...")

    # create smoothed target image T-tilde
    target_smoothed = edge_aware_filter(target)

    # 3.mixed Poisson editing
    C = poisson_edit(source, target_smoothed.copy(), mask.copy(), offset)

    # 4. detail transfer
    t_float = target.astype(np.float32)
    ts_float = target_smoothed.astype(np.float32)
    c_float = C.astype(np.float32)

    details = t_float - ts_float 
    final_result = c_float + details 
    
    # clip values to valid range
    final_result = np.clip(final_result, 0, 255).astype(np.uint8)

    # save final result
    cv2.imwrite(path.join(scr_dir, "texture_aware_final.png"), final_result)
    print("Completed! Result saved at texture_aware_final.png")

if __name__ == '__main__':
    main()