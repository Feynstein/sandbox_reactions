// M1-R2 scratch harness: lens <adapter> <bench_n> <jobs.txt>; each job line: params cells table bb dim out.raw
use sr_engine::gpu::Gpu;

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let gpu = pollster::block_on(Gpu::new_headless(Some(&a[1]))).map_err(|_| "no adapter").unwrap();
    let (d, q) = (&gpu.device, &gpu.queue);
    println!("adapter {:?}", gpu.adapter.get_info().name);
    let bench: usize = a[2].parse().unwrap();
    let module = d.create_shader_module(wgpu::ShaderModuleDescriptor { label: None, source: wgpu::ShaderSource::Wgsl(include_str!("lens.wgsl").into()) });
    let pipe = d.create_compute_pipeline(&wgpu::ComputePipelineDescriptor { label: None, layout: None, module: &module, entry_point: Some("main"), compilation_options: Default::default(), cache: None });
    let buf = |bytes: &[u8], usage: wgpu::BufferUsages| {
        let b = d.create_buffer(&wgpu::BufferDescriptor { label: None, size: bytes.len() as u64, usage: usage | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        q.write_buffer(&b, 0, bytes);
        b
    };
    let empty = |size: u64, usage: wgpu::BufferUsages| d.create_buffer(&wgpu::BufferDescriptor { label: None, size, usage, mapped_at_creation: false });
    for line in std::fs::read_to_string(&a[3]).unwrap().lines() {
        let f: Vec<&str> = line.split_whitespace().collect();
        let params = std::fs::read(f[0]).unwrap();
        let w = u32::from_le_bytes(params[32..36].try_into().unwrap());
        let h = u32::from_le_bytes(params[36..40].try_into().unwrap());
        let size = u64::from(w * h) * 4;
        use wgpu::BufferUsages as U;
        let bufs = [
            buf(&params, U::UNIFORM),
            buf(&std::fs::read(f[1]).unwrap(), U::STORAGE),
            buf(&std::fs::read(f[2]).unwrap(), U::STORAGE),
            buf(&std::fs::read(f[3]).unwrap(), U::STORAGE),
            buf(&std::fs::read(f[4]).unwrap(), U::STORAGE),
            empty(size, U::STORAGE | U::COPY_SRC),
        ];
        let entries: Vec<_> = bufs.iter().enumerate().map(|(i, b)| wgpu::BindGroupEntry { binding: i as u32, resource: b.as_entire_binding() }).collect();
        let group = d.create_bind_group(&wgpu::BindGroupDescriptor { label: None, layout: &pipe.get_bind_group_layout(0), entries: &entries });
        let queries = d.create_query_set(&wgpu::QuerySetDescriptor { label: None, ty: wgpu::QueryType::Timestamp, count: 2 });
        let resolve = empty(16, U::QUERY_RESOLVE | U::COPY_SRC);
        let stage_t = empty(16, U::MAP_READ | U::COPY_DST);
        let run = |timed: bool| -> f64 {
            let mut e = d.create_command_encoder(&Default::default());
            {
                let tw = timed.then(|| wgpu::ComputePassTimestampWrites { query_set: &queries, beginning_of_pass_write_index: Some(0), end_of_pass_write_index: Some(1) });
                let mut c = e.begin_compute_pass(&wgpu::ComputePassDescriptor { label: None, timestamp_writes: tw });
                c.set_pipeline(&pipe);
                c.set_bind_group(0, &group, &[]);
                c.dispatch_workgroups(w.div_ceil(8), h.div_ceil(8), 1);
            }
            if timed {
                e.resolve_query_set(&queries, 0..2, &resolve, 0);
                e.copy_buffer_to_buffer(&resolve, 0, &stage_t, 0, 16);
            }
            q.submit([e.finish()]);
            if !timed {
                d.poll(wgpu::PollType::wait_indefinitely()).unwrap();
                return 0.0;
            }
            stage_t.map_async(wgpu::MapMode::Read, .., |r| r.unwrap());
            d.poll(wgpu::PollType::wait_indefinitely()).unwrap();
            let t: Vec<u64> = stage_t.get_mapped_range(..).unwrap().as_chunks::<8>().0.iter().map(|b| u64::from_le_bytes(*b)).collect();
            stage_t.unmap();
            (t[1] - t[0]) as f64 * f64::from(q.get_timestamp_period()) * 1e-6
        };
        run(false);
        if bench > 0 {
            for _ in 0..20 { run(true); }
            let mut ms: Vec<f64> = (0..bench).map(|_| run(true)).collect();
            ms.sort_by(f64::total_cmp);
            println!("{} {}x{} ms median {:.3} p10 {:.3} p90 {:.3}", f[0], w, h, ms[ms.len() / 2], ms[ms.len() / 10], ms[ms.len() * 9 / 10]);
        }
        let stage = empty(size, U::MAP_READ | U::COPY_DST);
        let mut e = d.create_command_encoder(&Default::default());
        e.copy_buffer_to_buffer(&bufs[5], 0, &stage, 0, size);
        q.submit([e.finish()]);
        stage.map_async(wgpu::MapMode::Read, .., |r| r.unwrap());
        d.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        std::fs::write(f[5], &stage.get_mapped_range(..).unwrap()[..]).unwrap();
    }
}
