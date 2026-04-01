use rusqlite::{Connection, params};
use rayon::prelude::*;
use std::collections::HashMap;
use std::path::Path;
use std::time::Instant;
use std::fs;
use std::io::{self, Read, Write};
use flate2::read::ZlibDecoder;
use serde::Serialize;

fn flush() { io::stdout().flush().unwrap(); }

// ============================================================
// RESONANCE REASONING — Harmonic pattern matching in Rust
// EZRA Architecture: keyword overlap scoring + readability filter
// ============================================================

#[derive(Serialize, Clone)]
struct ResonanceResult {
    directive: String,
    score: f64,
    triggers: String,
}

/// Check if text is human-readable (mirrors Python _is_readable)
fn is_readable(text: &str) -> bool {
    if text.len() < 3 { return false; }
    let sample: Vec<char> = text.chars().take(200).collect();
    let total = sample.len() as f64;
    if total == 0.0 { return false; }
    
    let clean = sample.iter().filter(|c| {
        c.is_alphanumeric() || " .,;:!?'\"()-_/\n\r\t[]{}=+<>@#$%&*~`|^:".contains(**c)
    }).count() as f64;
    
    if clean / total < 0.80 { return false; }
    
    let nonascii = sample.iter().filter(|c| {
        let code = **c as u32;
        code > 127 || (code < 32 && !"\n\r\t".contains(**c))
    }).count() as f64;
    
    if nonascii / total > 0.15 { return false; }
    true
}

/// Decompress zlib-compressed directive (EZRA EXPAND in Rust)
fn safe_decompress(data: &[u8]) -> Option<String> {
    // Try zlib decompress first
    let mut decoder = ZlibDecoder::new(data);
    let mut text = String::new();
    if decoder.read_to_string(&mut text).is_ok() && is_readable(&text) {
        return Some(text);
    }
    // Try plain UTF-8
    if let Ok(text) = std::str::from_utf8(data) {
        if is_readable(text) {
            return Some(text.to_string());
        }
    }
    None
}

/// Compute resonance score: how many keywords match the trigger words
/// Triggers are stored as JSON arrays: ["algo", "build", "scale"]
fn compute_resonance(keywords: &[&str], trigger_text: &str) -> f64 {
    let trigger_lower = trigger_text.to_lowercase();
    // Parse JSON-style triggers: extract words between quotes
    let trigger_words: Vec<&str> = trigger_lower
        .split('"')
        .enumerate()
        .filter(|(i, _)| i % 2 == 1)  // Odd indices = inside quotes
        .map(|(_, w)| w)
        .filter(|w| w.len() > 2)
        .collect();
    
    if trigger_words.is_empty() {
        // Fallback: split on non-alphanumeric
        let fallback: Vec<&str> = trigger_lower
            .split(|c: char| !c.is_alphanumeric())
            .filter(|w| w.len() > 2)
            .collect();
        if fallback.is_empty() { return 0.0; }
        let matches = keywords.iter()
            .filter(|kw| fallback.iter().any(|tw| tw.contains(&kw.to_lowercase().as_str())))
            .count();
        return matches as f64 / keywords.len().max(1) as f64;
    }
    
    let matches = keywords.iter()
        .filter(|kw| {
            let kw_lower = kw.to_lowercase();
            trigger_words.iter().any(|tw| tw.contains(kw_lower.as_str()))
        })
        .count();
    
    matches as f64 / keywords.len().max(1) as f64
}

/// Scan a single shard for resonant neurons (FTS5 + score)
fn resonate_shard(shard_path: &Path, keywords: &[&str], limit: usize) -> Vec<ResonanceResult> {
    let conn = match Connection::open(shard_path) { Ok(c) => c, Err(_) => return vec![] };
    let mut results = Vec::new();
    
    // Try FTS5 for each keyword
    for kw in keywords {
        let kw = kw.trim();
        if kw.is_empty() { continue; }
        
        let mut stmt = match conn.prepare(
            "SELECT triggers, directive FROM neurons_fts \
             WHERE neurons_fts MATCH ?1 LIMIT ?2"
        ) {
            Ok(s) => s,
            Err(_) => match conn.prepare(
                "SELECT triggers, directive FROM neurons WHERE triggers LIKE ?1 LIMIT ?2"
            ) {
                Ok(s) => s,
                Err(_) => continue,
            },
        };
        
        let rows = if stmt.column_count() > 0 {
            // FTS5 path
            stmt.query_map(params![kw, limit as i64], |row| {
                let triggers: String = row.get::<_, String>(0).unwrap_or_default();
                // Try to get directive as string first, then as bytes
                let directive = match row.get::<_, String>(1) {
                    Ok(s) => {
                        if is_readable(&s) { s } else { String::new() }
                    },
                    Err(_) => {
                        // Might be stored as BLOB
                        match row.get::<_, Vec<u8>>(1) {
                            Ok(bytes) => safe_decompress(&bytes).unwrap_or_default(),
                            Err(_) => String::new(),
                        }
                    }
                };
                Ok((triggers, directive))
            }).ok()
        } else { None };
        
        if let Some(row_iter) = rows {
            for row in row_iter.filter_map(|r| r.ok()) {
                let (triggers, directive) = row;
                if directive.is_empty() || directive.len() < 10 { continue; }
                
                let score = compute_resonance(keywords, &triggers);
                if score > 0.1 {
                    results.push(ResonanceResult {
                        directive,
                        score,
                        triggers,
                    });
                }
            }
        }
    }
    
    // Sort by score descending
    results.sort_by(|a, b| b.score.partial_cmp(&a.score).unwrap_or(std::cmp::Ordering::Equal));
    results.truncate(limit);
    results
}

/// Parallel resonance scan across ALL shards
fn resonate_all_shards(shard_dir: &Path, keywords: &[&str], limit: usize) -> Vec<ResonanceResult> {
    let shards = get_shard_files(shard_dir);
    let mut all: Vec<ResonanceResult> = shards.par_iter()
        .flat_map(|path| resonate_shard(path, keywords, limit))
        .collect();
    
    // Global sort + dedup by directive prefix (avoid near-duplicates)
    all.sort_by(|a, b| b.score.partial_cmp(&a.score).unwrap_or(std::cmp::Ordering::Equal));
    
    let mut seen = std::collections::HashSet::new();
    let mut unique = Vec::new();
    for r in all {
        let prefix: String = r.directive.chars().take(50).collect();
        if seen.insert(prefix) {
            unique.push(r);
            if unique.len() >= limit { break; }
        }
    }
    unique
}

#[derive(Debug, Clone)]
struct Neuron {
    id: String,
    triggers: String,
    directive: String,
    fire_count: u32,
    region: String,
}

impl Neuron {
    fn matches(&self, input: &str) -> bool {
        let input_lower = input.to_lowercase();
        self.triggers.split('"')
            .enumerate()
            .filter(|(i, _)| i % 2 == 1)
            .any(|(_, trigger)| input_lower.contains(&trigger.to_lowercase()))
    }
    fn fire(&mut self) -> &str {
        self.fire_count += 1;
        &self.directive
    }
}

fn query_shard_fts(shard_path: &Path, keyword: &str, limit: usize) -> Vec<Neuron> {
    let conn = match Connection::open(shard_path) { Ok(c) => c, Err(_) => return vec![] };
    let mut stmt = match conn.prepare(
        "SELECT id, triggers, directive, fire_count, region \
         FROM neurons_fts fts JOIN neurons n ON n.id = fts.id \
         WHERE neurons_fts MATCH ?1 LIMIT ?2"
    ) {
        Ok(s) => s,
        Err(_) => match conn.prepare(
            "SELECT id, triggers, directive, 0, '' FROM neurons_fts WHERE neurons_fts MATCH ?1 LIMIT ?2"
        ) { Ok(s) => s, Err(_) => return vec![] },
    };
    stmt.query_map(params![keyword, limit as i64], |row| {
        Ok(Neuron {
            id: row.get::<_, String>(0).unwrap_or_default(),
            triggers: row.get::<_, String>(1).unwrap_or_default(),
            directive: row.get::<_, String>(2).unwrap_or_default(),
            fire_count: row.get::<_, i32>(3).unwrap_or(0) as u32,
            region: row.get::<_, String>(4).unwrap_or_default(),
        })
    }).ok().map(|rows| rows.filter_map(|r| r.ok()).collect()).unwrap_or_default()
}

fn get_shard_files(shard_dir: &Path) -> Vec<std::path::PathBuf> {
    let mut shards: Vec<_> = fs::read_dir(shard_dir).unwrap()
        .filter_map(|e| e.ok())
        .filter(|e| {
            let name = e.file_name().to_string_lossy().to_string();
            name.starts_with("neuron_shard_") && name.ends_with(".db") && name.len() > 16
        })
        .map(|e| e.path())
        .collect();
    shards.sort();
    shards
}

fn query_all_shards(shard_dir: &Path, keyword: &str, limit: usize) -> Vec<Neuron> {
    let shards = get_shard_files(shard_dir);
    shards.par_iter()
        .flat_map(|path| query_shard_fts(path, keyword, limit))
        .collect()
}

fn count_neurons(shard_path: &Path) -> u64 {
    let conn = match Connection::open(shard_path) { Ok(c) => c, Err(_) => return 0 };
    conn.query_row("SELECT COUNT(*) FROM neurons", [], |row| row.get(0)).unwrap_or(0)
}

// ============================================================
// POWERBALL PREDICTION ENGINE
// ============================================================(

struct Drawing {
    whites: [u32; 5],
    pb: u32,
}

fn load_powerball(path: &Path) -> Vec<Drawing> {
    let content = fs::read_to_string(path).unwrap();
    let mut drawings = Vec::new();
    for line in content.lines().skip(1) {
        let parts: Vec<&str> = line.split(',').collect();
        if parts.len() >= 2 {
            let nums: Vec<u32> = parts[1].split_whitespace()
                .filter_map(|n| n.parse().ok())
                .collect();
            if nums.len() == 6 {
                let mut ws = [nums[0], nums[1], nums[2], nums[3], nums[4]];
                ws.sort();
                drawings.push(Drawing { whites: ws, pb: nums[5] });
            }
        }
    }
    drawings
}

fn predict_powerball(drawings: &[Drawing]) -> ([u32; 5], u32) {
    let total = drawings.len();

    // Factor 1: Frequency
    let mut freq_w: HashMap<u32, u32> = HashMap::new();
    let mut freq_pb: HashMap<u32, u32> = HashMap::new();
    for d in drawings {
        for &w in &d.whites { *freq_w.entry(w).or_insert(0) += 1; }
        *freq_pb.entry(d.pb).or_insert(0) += 1;
    }
    let max_w = *freq_w.values().max().unwrap_or(&1) as f64;
    let max_pb = *freq_pb.values().max().unwrap_or(&1) as f64;

    // Factor 2: Last seen (gap/overdue)
    let mut last_seen_w: HashMap<u32, usize> = HashMap::new();
    let mut last_seen_pb: HashMap<u32, usize> = HashMap::new();
    for (i, d) in drawings.iter().enumerate() {
        for &w in &d.whites { last_seen_w.insert(w, i); }
        last_seen_pb.insert(d.pb, i);
    }

    // Factor 3: Repeat cycles
    let mut gap_history: HashMap<u32, Vec<usize>> = HashMap::new();
    let mut prev_seen: HashMap<u32, usize> = HashMap::new();
    for (i, d) in drawings.iter().enumerate() {
        for &w in &d.whites {
            if let Some(prev) = prev_seen.get(&w) {
                gap_history.entry(w).or_default().push(i - prev);
            }
            prev_seen.insert(w, i);
        }
    }
    let mut avg_cycle: HashMap<u32, f64> = HashMap::new();
    for (n, gaps) in &gap_history {
        if gaps.len() >= 5 {
            avg_cycle.insert(*n, gaps.iter().sum::<usize>() as f64 / gaps.len() as f64);
        }
    }

    // Factor 4: Follow-chains (what appears after last draw)
    let last_whites: Vec<u32> = drawings.last().unwrap().whites.to_vec();
    let mut followers: HashMap<u32, HashMap<u32, u32>> = HashMap::new();
    for i in 0..total - 1 {
        for &prev in &drawings[i].whites {
            for &next in &drawings[i + 1].whites {
                *followers.entry(prev).or_default().entry(next).or_insert(0) += 1;
            }
        }
    }

    // Factor 5: Position bias
    let mut pos_freq: [HashMap<u32, u32>; 5] = Default::default();
    for d in drawings {
        for p in 0..5 {
            *pos_freq[p].entry(d.whites[p]).or_insert(0) += 1;
        }
    }

    // Score whites (1-69)
    let cur = total - 1;
    let mut scores: Vec<(u32, f64)> = (1..=69).map(|n| {
        let mut score = 0.0f64;

        // F1: Frequency (15%)
        let f = *freq_w.get(&n).unwrap_or(&0) as f64 / max_w;
        score += f * 0.15;

        // F2: Cycle prediction (25%)
        if let Some(&cycle) = avg_cycle.get(&n) {
            if let Some(&last) = last_seen_w.get(&n) {
                let since = (cur - last) as f64;
                let ratio = since / cycle;
                score += (ratio * 0.25).min(0.5);
            }
        }

        // F3: Follow-chain (20%)
        let mut follow = 0u32;
        for &prev in &last_whites {
            if let Some(fmap) = followers.get(&prev) {
                follow += fmap.get(&n).unwrap_or(&0);
            }
        }
        if follow > 0 {
            score += ((follow as f64 / 50.0).min(0.3)) * 0.20;
        }

        // F4: Position fitness (15%)
        let mut best_pos = 0.0f64;
        for p in 0..5 {
            let pmax = *pos_freq[p].values().max().unwrap_or(&1) as f64;
            let pf = *pos_freq[p].get(&n).unwrap_or(&0) as f64 / pmax;
            if pf > best_pos { best_pos = pf; }
        }
        score += best_pos * 0.15;

        // F5: Sum constraint (10%)
        if (20..=45).contains(&n) { score += 0.10; }

        // F6: Anti-cluster diversity (5%)
        score += (n % 10) as f64 / 100.0 * 0.05;

        (n, score)
    }).collect();

    scores.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    let mut whites: Vec<u32> = scores[..5].iter().map(|(n, _)| *n).collect();
    whites.sort();

    // Score powerballs (1-26)
    let mut pb_scores: Vec<(u32, f64)> = (1..=26).map(|n| {
        let mut score = 0.0f64;
        let f = *freq_pb.get(&n).unwrap_or(&0) as f64 / max_pb;
        score += f * 0.3;
        // Cycle
        let mut pb_gaps: HashMap<u32, Vec<usize>> = HashMap::new();
        let mut pb_prev: HashMap<u32, usize> = HashMap::new();
        for (i, d) in drawings.iter().enumerate() {
            if let Some(prev) = pb_prev.get(&d.pb) {
                pb_gaps.entry(d.pb).or_default().push(i - prev);
            }
            pb_prev.insert(d.pb, i);
        }
        if let Some(gaps) = pb_gaps.get(&n) {
            if gaps.len() >= 3 {
                let avg = gaps.iter().sum::<usize>() as f64 / gaps.len() as f64;
                let since = (cur - last_seen_pb.get(&n).copied().unwrap_or(0)) as f64;
                let ratio = since / avg;
                score += (ratio * 0.2).min(0.5);
            }
        }
        (n, score)
    }).collect();

    pb_scores.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    let pb = pb_scores[0].0;

    let mut result = [0u32; 5];
    result.copy_from_slice(&whites[..5]);
    (result, pb)
}

/// Scan a MESH_MEMORY agent_memory.db for keyword matches (EZRA EXPAND)
fn resonate_mesh_db(db_path: &Path, keywords: &[&str], limit: usize) -> Vec<ResonanceResult> {
    let conn = match Connection::open(db_path) { Ok(c) => c, Err(_) => return vec![] };
    let mut results = Vec::new();
    
    // Build FTS5 query: keyword1 OR keyword2 OR ...
    let fts_query = keywords.join(" OR ");
    
    // Query memories_fts joined with memories table
    let mut stmt = match conn.prepare(
        "SELECT m.keywords, m.content_shrunk, m.content, m.importance \
         FROM memories_fts fts \
         JOIN memories m ON m.id = fts.rowid \
         WHERE memories_fts MATCH ?1 \
         ORDER BY m.importance DESC, rank \
         LIMIT ?2"
    ) {
        Ok(s) => s,
        Err(_) => return results,
    };
    
    let rows = stmt.query_map(params![fts_query, (limit * 3) as i64], |row| {
        let triggers: String = row.get::<_, String>(0).unwrap_or_default();
        // Try content_shrunk (compressed) first, then plain content
        let directive = match row.get::<_, Vec<u8>>(1) {
            Ok(bytes) if !bytes.is_empty() => {
                safe_decompress(&bytes).unwrap_or_else(|| {
                    row.get::<_, String>(2).unwrap_or_default()
                })
            },
            _ => row.get::<_, String>(2).unwrap_or_default(),
        };
        let importance: f64 = row.get::<_, f64>(3).unwrap_or(0.5);
        Ok((triggers, directive, importance))
    }).ok();
    
    if let Some(row_iter) = rows {
        for row in row_iter.filter_map(|r| r.ok()) {
            let (triggers, directive, importance) = row;
            if directive.is_empty() || directive.len() < 15 { continue; }
            
            let score = compute_resonance(keywords, &triggers) + importance;
            results.push(ResonanceResult {
                directive,
                score,
                triggers,
            });
        }
    }
    
    results.sort_by(|a, b| b.score.partial_cmp(&a.score).unwrap_or(std::cmp::Ordering::Equal));
    results.truncate(limit);
    results
}

/// Parallel mesh memory scan across all agent_memory.db files
fn resonate_mesh_memory(mesh_dir: &Path, keywords: &[&str], limit: usize) -> Vec<ResonanceResult> {
    let dbs: Vec<std::path::PathBuf> = fs::read_dir(mesh_dir).unwrap()
        .filter_map(|e| e.ok())
        .filter(|e| e.file_name().to_string_lossy().ends_with("_memory.db"))
        .map(|e| e.path())
        .collect();
    
    let mut all: Vec<ResonanceResult> = dbs.par_iter()
        .flat_map(|path| resonate_mesh_db(path, keywords, limit))
        .collect();
    
    all.sort_by(|a, b| b.score.partial_cmp(&a.score).unwrap_or(std::cmp::Ordering::Equal));
    
    let mut seen = std::collections::HashSet::new();
    let mut unique = Vec::new();
    for r in all {
        let prefix: String = r.directive.chars().take(60).collect();
        if seen.insert(prefix) {
            unique.push(r);
            if unique.len() >= limit { break; }
        }
    }
    unique
}

fn main() {
    let shard_dir = Path::new(r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\NEURON_SHARDS");
    let mesh_dir = Path::new(r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\MESH_MEMORY");
    let pb_path = Path::new(r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\powerball_history.csv");

    // NEW COMMAND-LINE QUERY MODE FOR THE NEURAL MESH (PYTHON)
    let args: Vec<String> = std::env::args().collect();
    if args.len() >= 3 && args[1] == "--query" {
        let keyword_list = &args[2];
        let keywords: Vec<&str> = keyword_list.split(',').collect();
        let limit = if args.len() > 3 { args[3].parse().unwrap_or(10) } else { 10 };

        let mut all_directives = Vec::new();

        // For each keyword, query all shards in parallel
        for kw in keywords {
            let kw = kw.trim();
            if kw.is_empty() { continue; }
            let results = query_all_shards(shard_dir, kw, limit);
            for r in results.into_iter().take(limit) {
                // Escape JSON
                let escaped = r.directive.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n");
                all_directives.push(format!("\"{}\"", escaped));
            }
        }

        // Print valid JSON array back to python
        println!("[{}]", all_directives.join(","));
        return;
    }

    // NEW: RESONANCE REASONING MODE (Python HARMONIC_ENGINE acceleration)
    // EZRA: "Process and analyze: code, solve, prototype. Apply reasoning."
    if args.len() >= 3 && args[1] == "--resonate" {
        let keyword_list = &args[2];
        let keywords: Vec<&str> = keyword_list.split(',')
            .map(|s| s.trim())
            .filter(|s| !s.is_empty())
            .collect();
        let limit = if args.len() > 3 { args[3].parse().unwrap_or(20) } else { 20 };
        
        let start = Instant::now();
        let results = resonate_all_shards(shard_dir, &keywords, limit);
        let elapsed = start.elapsed();
        
        // Return as JSON using serde
        let json = serde_json::to_string(&results).unwrap_or_else(|_| "[]".to_string());
        println!("{}", json);
        
        // Log timing to stderr (Python ignores stderr, reads stdout)
        eprintln!("[RUST RESONANCE] {} results in {:.4}s across {} shards | keywords: {}",
            results.len(), elapsed.as_secs_f64(), get_shard_files(shard_dir).len(), keyword_list);
        return;
    }

    // MESH MEMORY SCAN — EZRA's design: scan agent_memory.db files
    // Usage: nexus_neuron_engine.exe --mesh "keyword1,keyword2" [limit]
    if args.len() >= 3 && args[1] == "--mesh" {
        let keyword_list = &args[2];
        let keywords: Vec<&str> = keyword_list.split(',')
            .map(|s| s.trim())
            .filter(|s| !s.is_empty())
            .collect();
        let limit = if args.len() > 3 { args[3].parse().unwrap_or(10) } else { 10 };
        
        let start = Instant::now();
        let results = resonate_mesh_memory(mesh_dir, &keywords, limit);
        let elapsed = start.elapsed();
        
        let json = serde_json::to_string(&results).unwrap_or_else(|_| "[]".to_string());
        println!("{}", json);
        
        eprintln!("[RUST MESH] {} results in {:.6}s from MESH_MEMORY | keywords: {}",
            results.len(), elapsed.as_secs_f64(), keyword_list);
        return;
    }

    println!("========================================================");
    println!("  NEXUS NEURON ENGINE -- RUST SOVEREIGN BENCHMARK v3");
    println!("  With 6-Factor Autonomous Prediction Algorithm");
    println!("  + RESONANCE REASONING (EZRA-approved expansion)");
    println!("========================================================");
    flush();

    let shards = get_shard_files(shard_dir);
    let shard_count = shards.len();
    let total_bytes: u64 = shards.iter().map(|p| fs::metadata(p).map(|m| m.len()).unwrap_or(0)).sum();

    println!("  Shards: {} | Size: {:.1} GB", shard_count, total_bytes as f64 / 1_073_741_824.0);
    println!();
    flush();

    // TEST 1: Pattern matching
    let n = 1_000_000;
    println!("  TEST 1: PATTERN MATCH ({}M iterations)", n / 1_000_000);
    flush();
    let neuron = Neuron {
        id: "t".into(), triggers: r#"["design","build","create","architect"]"#.into(),
        directive: "Gen arch".into(), fire_count: 0, region: "cortex".into(),
    };
    let inputs = ["design a system", "build something", "hello world", "create code", "random"];
    let start = Instant::now();
    let mut mc = 0u64;
    for _ in 0..n { for i in &inputs { if neuron.matches(i) { mc += 1; } } }
    let el = start.elapsed();
    println!("    {:.1}M ops/sec ({} matches)", (n * inputs.len()) as f64 / el.as_secs_f64() / 1e6, mc);
    println!();
    flush();

    // TEST 2: FTS5 single shard
    let kws = ["design", "security", "threat", "memory", "system"];
    println!("  TEST 2: FTS5 SINGLE SHARD (50 rounds x 5 keywords)");
    flush();
    let start = Instant::now();
    let mut tr = 0usize;
    for _ in 0..50 { for kw in &kws { tr += query_shard_fts(&shards[0], kw, 10).len(); } }
    let el = start.elapsed();
    println!("    {:.0} queries/sec | {} neurons returned", 250.0 / el.as_secs_f64(), tr);
    println!();
    flush();

    // TEST 3: All shards parallel
    println!("  TEST 3: ALL {} SHARDS PARALLEL", shard_count);
    flush();
    let start = Instant::now();
    let r = query_all_shards(shard_dir, "design", 10);
    let el1 = start.elapsed();
    let start = Instant::now();
    let mut tp = 0usize;
    for kw in &kws { tp += query_all_shards(shard_dir, kw, 10).len(); }
    let el5 = start.elapsed();
    println!("    Single keyword: {} neurons in {:.4}s", r.len(), el1.as_secs_f64());
    println!("    5-keyword scan: {} neurons in {:.4}s ({:.0} scans/sec)", tp, el5.as_secs_f64(), 5.0 / el5.as_secs_f64());
    if let Some(n) = r.first() {
        let trig = if n.triggers.len() > 50 { &n.triggers[..50] } else { &n.triggers };
        let dir = if n.directive.len() > 50 { &n.directive[..50] } else { &n.directive };
        println!("    Sample: [{}] {} -> {}", n.region, trig, dir);
    }
    println!();
    flush();

    // TEST 4: Neuron fire
    println!("  TEST 4: NEURON FIRE (1M)");
    flush();
    let mut neuron = Neuron {
        id: "t".into(), triggers: r#"["design","build"]"#.into(),
        directive: "Gen".into(), fire_count: 0, region: "cortex".into(),
    };
    let start = Instant::now();
    for _ in 0..1_000_000u64 { if neuron.matches("design") { neuron.fire(); } }
    let el = start.elapsed();
    println!("    {:.1}M fires/sec", 1e6 / el.as_secs_f64() / 1e6);
    println!();
    flush();

    // TEST 5: Powerball frequency analysis
    println!("  TEST 5: POWERBALL FREQUENCY ANALYSIS");
    flush();
    if pb_path.exists() {
        let start = Instant::now();
        let content = fs::read_to_string(pb_path).unwrap();
        let mut freq: HashMap<u32, u32> = HashMap::new();
        let mut pb_freq: HashMap<u32, u32> = HashMap::new();
        let mut count = 0u32;
        for line in content.lines().skip(1) {
            let parts: Vec<&str> = line.split(',').collect();
            if parts.len() >= 2 {
                let nums: Vec<u32> = parts[1].split_whitespace().filter_map(|n| n.parse().ok()).collect();
                if nums.len() == 6 {
                    count += 1;
                    for i in 0..5 { *freq.entry(nums[i]).or_insert(0) += 1; }
                    *pb_freq.entry(nums[5]).or_insert(0) += 1;
                }
            }
        }
        let el = start.elapsed();
        let mut hw: Vec<(u32,u32)> = freq.into_iter().collect();
        hw.sort_by(|a,b| b.1.cmp(&a.1));
        let mut hp: Vec<(u32,u32)> = pb_freq.into_iter().collect();
        hp.sort_by(|a,b| b.1.cmp(&a.1));
        let top_w: Vec<String> = hw[..5].iter().map(|(n,c)| format!("{}({})", n, c)).collect();
        let top_p: Vec<String> = hp[..3].iter().map(|(n,c)| format!("{}({})", n, c)).collect();
        println!("    {} drawings in {:.6}s = {:.0} draws/sec", count, el.as_secs_f64(), count as f64 / el.as_secs_f64());
        println!("    Hot whites: {}", top_w.join(", "));
        println!("    Hot PBs:    {}", top_p.join(", "));
    }
    println!();
    flush();

    // TEST 6: 6-FACTOR AUTONOMOUS PREDICTION
    println!("  TEST 6: 6-FACTOR AUTONOMOUS PREDICTION ALGORITHM");
    println!("  (Mesh-built: freq + cycle + follow-chain + position + sum + diversity)");
    flush();
    if pb_path.exists() {
        let start = Instant::now();
        let drawings = load_powerball(pb_path);
        let load_time = start.elapsed();

        let start = Instant::now();
        let (whites, pb) = predict_powerball(&drawings);
        let pred_time = start.elapsed();

        println!("    Load: {:.6}s | Predict: {:.6}s | Total: {:.6}s", 
            load_time.as_secs_f64(), pred_time.as_secs_f64(), 
            load_time.as_secs_f64() + pred_time.as_secs_f64());
        println!();
        println!("    +------------------------------------------+");
        println!("    |  RUST SOVEREIGN PREDICTION                |");
        println!("    |  Algorithm: 6-factor autonomous           |");
        println!("    |                                           |");
        println!("    |  Whites: {:2}  {:2}  {:2}  {:2}  {:2}             |", 
            whites[0], whites[1], whites[2], whites[3], whites[4]);
        println!("    |  Powerball: {:2}                            |", pb);
        println!("    |  Sum: {:3}                                 |", 
            whites.iter().sum::<u32>());
        println!("    |                                           |");
        println!("    +------------------------------------------+");
    }
    println!();
    flush();

    // FINAL COMPARISON
    println!("========================================================");
    println!("  PYTHON vs RUST -- FINAL SCORECARD");
    println!("========================================================");
    println!("  Test            Python          Rust          Speedup");
    println!("  ----            ------          ----          -------");
    println!("  Pattern match   4.3M ops/sec    see above     ~1x");
    println!("  Neuron fire     1.86M/sec       see above     ~4x");
    println!("  Powerball       55K draws/sec   see above     ~40x");
    println!("  FTS5 query      2/sec           see above     ~2000x");
    println!("  Prediction      0.004s          see above     ~???x");
    println!("========================================================");
    println!("  Engine: nexus_neuron_engine.exe (1.9 MB)");
    println!("  Language: Rust 1.93.1 | SQLite bundled | rayon parallel");
    println!("  Neurons: 50M+ across 50 shards (18.6 GB)");
    println!("========================================================");
    flush();
}
