//! Three small measurements for lesson 22: how many parallel sums a float dot product needs, what the order of
//! memory access costs, and how a memory-mapped file opens. Usage: lanes <file of f32 vectors>
use ragcore::{simd::*, vecfile::{self, VecFile}};
use rand::{seq::SliceRandom, Rng, SeedableRng};
use std::{arch::aarch64::*, hint::black_box, time::Instant};
fn dot<const K: usize>(a: &[f32], b: &[f32]) -> f32 {
    unsafe {
        let (pa, pb) = (a.as_ptr(), b.as_ptr());
        let mut s = [vdupq_n_f32(0.0); K];
        let mut i = 0;
        while i + 4 * K <= a.len() {
            for (k, acc) in s.iter_mut().enumerate() { *acc = vfmaq_f32(*acc, vld1q_f32(pa.add(i + 4 * k)), vld1q_f32(pb.add(i + 4 * k))); }
            i += 4 * K;
        }
        let mut t = s[0];
        for x in &s[1..] { t = vaddq_f32(t, *x); }
        vaddvq_f32(t)
    }
}
fn best(mut f: impl FnMut() -> f64) -> f64 { (0..15).map(|_| f()).fold(f64::MAX, f64::min) }
fn main() {
    let d = 384;
    let mut r = rand_chacha::ChaCha8Rng::seed_from_u64(1);
    let m: Vec<f32> = (0..64 * d).map(|_| r.random::<f32>() - 0.5).collect();
    let q: Vec<f32> = (0..d).map(|_| r.random::<f32>() - 0.5).collect();
    let run = |f: fn(&[f32], &[f32]) -> f32| best(|| { let t = Instant::now(); for _ in 0..2000 { for x in m.chunks(d) { black_box(f(black_box(&q), x)); } } t.elapsed().as_nanos() as f64 / 128000.0 });
    let sums = [(0, run(dot_f32_scalar)), (1, run(dot::<1>)), (2, run(dot::<2>)), (4, run(dot::<4>)), (8, run(dot::<8>)), (16, run(dot::<16>))];
    // one million int8 vectors, read in order and in random order
    let n = 1_000_000;
    let big: Vec<i8> = (0..n * d).map(|i| (i * 31 % 251) as i8).collect();
    let qi: Vec<i8> = (0..d).map(|_| r.random()).collect();
    let mut o: Vec<u32> = (0..n as u32).collect();
    let pass = |o: &[u32]| (0..5).map(|_| { let t = Instant::now(); for &i in o { black_box(dot_i8(&qi, &big[i as usize * d..(i as usize + 1) * d])); } t.elapsed().as_nanos() as f64 / n as f64 }).fold(f64::MAX, f64::min);
    let seq = pass(&o);
    o.shuffle(&mut r);
    let rnd = pass(&o);
    // a mapped file against reading it all
    let p = std::env::temp_dir().join("lanes.vec");
    vecfile::write(&p, d, &big).unwrap();
    let t = Instant::now(); let v = std::fs::read(&p).unwrap(); let read = t.elapsed().as_secs_f64() * 1e3; black_box(v.len());
    let t = Instant::now(); let f = VecFile::<i8>::open(&p).unwrap(); let open = t.elapsed().as_secs_f64() * 1e3;
    let t = Instant::now(); black_box(dot_i8(&qi, f.row(777_777))); let one = t.elapsed().as_secs_f64() * 1e6;
    let scan = || { let t = Instant::now(); for i in 0..n { black_box(dot_i8(&qi, f.row(i))); } t.elapsed().as_secs_f64() * 1e3 };
    let (first, second) = (scan(), scan());
    std::fs::remove_file(&p).ok();
    println!("{}", serde_json::json!({"sums_ns":sums,"sequential_ns":seq,"random_ns":rnd,"read_ms":read,"open_ms":open,"one_row_us":one,"first_scan_ms":first,"second_scan_ms":second,"big_plus_one":(1e8f32+1.0)-1e8f32}));
}
