//! M1-R3 probe, scratch copy only: five GPU marks a frame (0 start · 1 copies · 2 steps · 3 summary · 4 draw).
use std::sync::OnceLock;

pub struct Probe {
    queries: wgpu::QuerySet,
    resolve: wgpu::Buffer,
    pub read: wgpu::Buffer,
    pub period_ns: f64,
}

pub static PROBE: OnceLock<Probe> = OnceLock::new();

pub fn init(device: &wgpu::Device, queue: &wgpu::Queue) {
    let queries = device.create_query_set(&wgpu::QuerySetDescriptor { label: Some("probe"), ty: wgpu::QueryType::Timestamp, count: 6 });
    let buffer = |usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some("probe"), size: 48, usage, mapped_at_creation: false });
    let resolve = buffer(wgpu::BufferUsages::QUERY_RESOLVE | wgpu::BufferUsages::COPY_SRC);
    let read = buffer(wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST);
    let _ = PROBE.set(Probe { queries, resolve, read, period_ns: f64::from(queue.get_timestamp_period()) });
}

pub fn mark(encoder: &mut wgpu::CommandEncoder, i: u32) {
    if let Some(p) = PROBE.get() {
        drop(encoder.begin_compute_pass(&wgpu::ComputePassDescriptor {
            label: Some("probe"),
            timestamp_writes: Some(wgpu::ComputePassTimestampWrites { query_set: &p.queries, beginning_of_pass_write_index: Some(i), end_of_pass_write_index: None }),
        }));
    }
}

pub fn resolve(encoder: &mut wgpu::CommandEncoder) {
    if let Some(p) = PROBE.get() {
        encoder.resolve_query_set(&p.queries, 0..6, &p.resolve, 0);
        encoder.copy_buffer_to_buffer(&p.resolve, 0, &p.read, 0, 48);
    }
}

/// The five marks of the frame just waited for, in ms from mark 0.
pub fn read(device: &wgpu::Device) -> [f64; 6] {
    let p = PROBE.get().expect("probe");
    p.read.map_async(wgpu::MapMode::Read, .., |r| r.expect("probe map"));
    device.poll(wgpu::PollType::wait_indefinitely()).expect("poll");
    let ticks: Vec<u64> = p.read.get_mapped_range(..).expect("range").as_chunks::<8>().0.iter().map(|b| u64::from_le_bytes(*b)).collect();
    p.read.unmap();
    std::array::from_fn(|i| ticks[i].saturating_sub(ticks[0]) as f64 * p.period_ns / 1e6)
}

/// CPU time added up under a name since the last `take` (ms).
pub static CPU: std::sync::Mutex<[f64; 4]> = std::sync::Mutex::new([0.0; 4]);

pub fn add(i: usize, from: std::time::Instant) {
    CPU.lock().unwrap()[i] += from.elapsed().as_secs_f64() * 1e3;
}

pub fn take() -> [f64; 4] {
    std::mem::take(&mut CPU.lock().unwrap())
}

/// M1-R3 lever trials, by environment variable.
pub fn env(name: &str) -> Option<u64> {
    std::env::var(name).ok().and_then(|v| v.parse().ok())
}
