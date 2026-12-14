//! Load generator for OpenAI-compatible servers: throughput and latency against concurrency.
//! Every prompt starts with a unique id so prefix caching cannot flatter the numbers.
use clap::Parser;
use ragcore::{
    llm::{Llm, Opts},
    stats::percentile,
};
use std::time::Instant;
#[derive(Parser)]
struct A {
    #[arg(long, default_value = "http://127.0.0.1:8100")]
    base: String,
    #[arg(long, default_value = "llm")]
    model: String,
    #[arg(long, default_value = "vllm")]
    name: String,
    #[arg(long, value_delimiter = ',', default_value = "1,4,16,32")]
    conc: Vec<usize>,
    #[arg(long, default_value_t = 800)]
    words: usize,
    #[arg(long, default_value_t = 64)]
    out: u32,
    #[arg(long, default_value_t = 32)]
    n: usize,
}
#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let a = A::parse();
    let l = Llm::new(&a.base, &a.model);
    let vocab = [
        "revenue", "segment", "policy", "index", "vector", "ledger", "margin", "storage", "river", "engine",
        "coverage", "clause", "harbor", "signal", "matrix", "orchard",
    ];
    let mk = |id: usize| {
        let mut s = format!("Run {id}. Read these words, then write a long story using them.\n");
        let mut x = id as u64 * 7919 + 17;
        for _ in 0..a.words {
            x = x.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            s.push_str(vocab[(x >> 60) as usize]);
            s.push(' ');
        }
        s
    };
    l.chat("", "hi", &Opts { max_tokens: 4, ..Default::default() }).await?;
    let mut id = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH)?.as_secs() as usize * 1000;
    for c in &a.conc {
        let n = if *c == 1 { a.n / 4 } else { a.n.max(*c * 2) };
        let p: Vec<_> = (0..n)
            .map(|_| {
                id += 1;
                (String::new(), mk(id))
            })
            .collect();
        let t = Instant::now();
        let r = l.many(&p, *c, &Opts { max_tokens: a.out, ..Default::default() }).await?;
        let s = t.elapsed().as_secs_f64();
        let (pt, ct): (u64, u64) = r.iter().fold((0, 0), |x, y| (x.0 + y.prompt_tokens, x.1 + y.completion_tokens));
        let ms: Vec<f64> = r.iter().map(|x| x.ms).collect();
        println!(
            "{}",
            serde_json::json!({"server":a.name,"concurrency":c,"requests":n,"seconds":s,"req_per_s":n as f64/s,"prompt_tok_s":pt as f64/s,"output_tok_s":ct as f64/s,
            "p50_ms":percentile(&ms,50.0),"p95_ms":percentile(&ms,95.0),"avg_prompt_tokens":pt as f64/n as f64})
        );
    }
    Ok(())
}
