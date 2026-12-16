use std::slice;

// Benchmark only. Python owns, validates, and keeps the three buffers disjoint.
// The two RGB sources are tightly packed and the destination has 1080*1920*3 bytes.
#[no_mangle]
pub unsafe extern "C" fn compose(
    dst: *mut u8, base: *const u8, tile: *const u8, w: usize, h: usize
) -> i32 {
    const OUT_STRIDE: usize = 1080 * 3;
    const SIZE: usize = OUT_STRIDE * 1920;
    if w == 0 || h == 0 || w > 1028 || h > 1436 { return 1; }
    let out = slice::from_raw_parts_mut(dst, SIZE);
    let backdrop = slice::from_raw_parts(base, SIZE);
    let art = slice::from_raw_parts(tile, w * h * 3);
    out.copy_from_slice(backdrop);
    let left = (514 - w / 2) * 3;
    let top = 718 - h / 2;
    let start = top.max(318);
    let stop = (top + h).min(1118);
    let row = w * 3;
    for y in start..stop {
        let d = y * OUT_STRIDE + left;
        let s = (y - top) * row;
        out[d..d+row].copy_from_slice(&art[s..s+row]);
    }
    0
}
