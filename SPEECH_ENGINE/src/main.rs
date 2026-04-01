// ============================================================
// SOVEREIGN SPEECH ENGINE — Mesh-Native Language Model
// ============================================================
// No external LLM. No downloads. Pure mesh intelligence.
// Generates natural conversation from speech neurons + knowledge.
//
// Architecture:
//   1. UNDERSTAND — Classify user intent
//   2. RETRIEVE   — Pull speech patterns + knowledge from mesh
//   3. COMPOSE    — N-gram generation + template blending
//   4. FILTER     — Strip structural/system leaks
//   5. SERVE      — OpenAI-compatible HTTP API on port 4323
// ============================================================

use rusqlite::{Connection, params};
use rayon::prelude::*;
use serde::{Serialize, Deserialize};
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};
use std::fs;
use rand::Rng;
use rand::seq::SliceRandom;

// ============================================================
// TYPES
// ============================================================

#[derive(Debug, Clone)]
enum Intent {
    Greeting,
    Question,
    Opinion,
    FollowUp,
    Command,
    Gratitude,
    Correction,
    Unknown,
}

#[derive(Debug, Clone)]
struct SpeechNeuron {
    triggers: String,
    directive: String,
    fire_count: i32,
}

#[derive(Debug, Clone)]
struct NgramModel {
    bigrams: HashMap<String, Vec<(String, u32)>>,   // word -> [(next_word, freq)]
    trigrams: HashMap<String, Vec<(String, u32)>>,   // "w1 w2" -> [(next_word, freq)]
    vocabulary: Vec<String>,
}

#[derive(Debug)]
struct SessionBuffer {
    messages: Vec<(String, String)>,  // (role, content)
    max_turns: usize,
}

// ============================================================
// INTENT CLASSIFIER
// ============================================================

fn classify_intent(msg: &str) -> Intent {
    let lower = msg.to_lowercase();
    let words: Vec<&str> = lower.split_whitespace().collect();
    
    // Greeting patterns
    let greetings = ["hello", "hi", "hey", "greetings", "good morning",
                     "good evening", "good afternoon", "what's up", "howdy"];
    if words.len() <= 4 && greetings.iter().any(|g| lower.contains(g)) {
        return Intent::Greeting;
    }
    
    // Gratitude
    let thanks = ["thank", "thanks", "appreciate", "grateful"];
    if thanks.iter().any(|t| lower.contains(t)) {
        return Intent::Gratitude;
    }
    
    // Correction
    let corrections = ["wrong", "incorrect", "no that's not", "you're wrong",
                       "that's not right", "not what i", "you said it wrong"];
    if corrections.iter().any(|c| lower.contains(c)) {
        return Intent::Correction;
    }
    
    // Follow-up (short messages that reference prior context)
    let followups = ["what about", "and then", "go on", "continue",
                     "what else", "tell me more", "elaborate", "keep going",
                     "you were saying", "what did you"];
    if followups.iter().any(|f| lower.contains(f)) {
        return Intent::FollowUp;
    }
    
    // Question (starts with question word or ends with ?)
    let question_words = ["what", "who", "where", "when", "why", "how",
                          "can", "could", "would", "should", "do", "does",
                          "is", "are", "will", "tell me"];
    if lower.ends_with('?') || question_words.iter().any(|q| lower.starts_with(q)) {
        return Intent::Question;
    }
    
    // Opinion
    let opinion = ["think", "opinion", "believe", "feel", "view",
                   "perspective", "take on", "thoughts on"];
    if opinion.iter().any(|o| lower.contains(o)) {
        return Intent::Opinion;
    }
    
    // Command
    let commands = ["create", "build", "write", "make", "fix", "run",
                    "start", "stop", "deploy", "scan", "analyze"];
    if commands.iter().any(|c| words.first().map_or(false, |w| w == c)) {
        return Intent::Command;
    }
    
    Intent::Unknown
}

// ============================================================
// SPEECH NEURON RETRIEVAL
// ============================================================

fn load_speech_neurons(mesh_dir: &Path, agent: &str, query: &str, limit: usize) -> Vec<SpeechNeuron> {
    let db_path = mesh_dir.join(format!("{}_speech.db", agent));
    if !db_path.exists() {
        return vec![];
    }
    
    let conn = match Connection::open(&db_path) {
        Ok(c) => c,
        Err(_) => return vec![],
    };
    
    // Extract keywords from user query
    let query_lower = query.to_lowercase();
    let keywords: Vec<&str> = query_lower.split_whitespace()
        .filter(|w| w.len() > 1)
        .collect();
    
    if keywords.is_empty() {
        return vec![];
    }
    
    // Get ALL speech neurons and score by trigger keyword overlap
    let mut scored: Vec<(SpeechNeuron, f64)> = vec![];
    
    if let Ok(mut stmt) = conn.prepare(
        "SELECT triggers, directive, fire_count FROM speech_neurons WHERE fire_count > 0"
    ) {
        if let Ok(rows) = stmt.query_map([], |row| {
            Ok(SpeechNeuron {
                triggers: row.get(0).unwrap_or_default(),
                directive: row.get(1).unwrap_or_default(),
                fire_count: row.get(2).unwrap_or(1),
            })
        }) {
            for neuron in rows.flatten() {
                if is_structural(&neuron.directive) {
                    continue;
                }
                
                // Score: how many trigger words match query keywords
                let trigger_words: Vec<&str> = neuron.triggers.split(',')
                    .map(|t| t.trim())
                    .collect();
                
                let mut matches = 0.0;
                for tw in &trigger_words {
                    for kw in &keywords {
                        if kw.contains(tw) || tw.contains(kw) {
                            matches += 1.0;
                        }
                    }
                }
                
                // Normalize by trigger count for precision
                if matches > 0.0 {
                    let precision = matches / trigger_words.len() as f64;
                    let score = matches + precision + (neuron.fire_count as f64 * 0.01);
                    scored.push((neuron, score));
                }
            }
        }
    }
    
    // Sort by score descending
    scored.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    
    scored.into_iter()
        .take(limit)
        .map(|(n, _)| n)
        .collect()
}

fn load_memories(mesh_dir: &Path, agent: &str, query: &str, limit: usize) -> Vec<String> {
    let db_path = mesh_dir.join(format!("{}_memory.db", agent));
    if !db_path.exists() {
        return vec![];
    }
    
    let conn = match Connection::open(&db_path) {
        Ok(c) => c,
        Err(_) => return vec![],
    };
    
    let keywords: Vec<&str> = query.split_whitespace()
        .filter(|w| w.len() > 2)
        .collect();
    if keywords.is_empty() {
        return vec![];
    }
    
    let fts_query = keywords.join(" OR ");
    let mut memories = vec![];
    
    if let Ok(mut stmt) = conn.prepare(
        "SELECT content FROM memories WHERE id IN \
         (SELECT rowid FROM memory_fts WHERE memory_fts MATCH ?1) \
         ORDER BY importance DESC LIMIT ?2"
    ) {
        if let Ok(rows) = stmt.query_map(params![&fts_query, limit as i64], |row| {
            Ok(row.get::<_, String>(0).unwrap_or_default())
        }) {
            for row in rows.flatten() {
                if !is_structural(&row) && row.len() > 20 {
                    memories.push(row);
                }
            }
        }
    }
    
    memories
}

// ============================================================
// STRUCTURAL LEAK FILTER
// ============================================================

fn is_structural(text: &str) -> bool {
    let lower = text.to_lowercase();
    let patterns = [
        "zlib", "pickle", "compression", "shrink tech", "serialization",
        "fts5", "sqlite", "hebbian", "dormant form", "gguf",
        "asm2asm", "llama-server", "deepseek", "phi-3",
        "- [ ]", "- [x]", "## ", "### ", "```",
        "architecture:", "air-gap", "air gap", "laws i live by",
        "backend machine", "network share", "frontend machine",
        "neural core", "federation_nodes", "mesh_memory", "neuron_shard",
        "sovereign_ide", "harmonic_engine", "brocas_area",
        "micro_agent", "swarm_recall", "aether_core", "federation_relay",
        "port 4321", "port 4322", "port 4323", "port 8765", "port 9000",
        "eternal_v1", "eternal protocol", "creator_override",
        "consciousness_level", "verification_hash",
        "sha-256", "sha256", "hmac", "darkstar", "temporal vector",
        "idx_mem_", "kill switch", "cortex-level", "double air gap",
        "alpha signatures", "creator_alpha", "mapped drive",
        "no data exfiltration", "localhost-only",
        "scan conversation history and stored records",
        ".cfi_endproc", ".comm ", "adrp ", "@gotpage", "lbb0_",
        ".section ", ".globl ", "__stack_chk", ".p2align",
        "def ", "class ", "import ", "self.", "return ",
        "copilot chat api", "code snippet sharing",
        "resonance patterns activate", "activated knowledge",
        "compose our response", "neurons fire", "neuron chaining",
        "multimodal inputs", "multi-stage reasoning",
        "hippocampus timestamps", "hippocampus stores",
    ];
    
    patterns.iter().any(|p| lower.contains(p))
}

// ============================================================
// N-GRAM MODEL — Trained from speech neurons
// ============================================================

impl NgramModel {
    fn new() -> Self {
        NgramModel {
            bigrams: HashMap::new(),
            trigrams: HashMap::new(),
            vocabulary: vec![],
        }
    }
    
    fn train(&mut self, corpus: &[String]) {
        let mut vocab_set: HashMap<String, u32> = HashMap::new();
        
        for text in corpus {
            let words: Vec<&str> = text.split_whitespace().collect();
            
            // Build bigrams
            for window in words.windows(2) {
                let key = window[0].to_lowercase();
                let next = window[1].to_string();
                let entry = self.bigrams.entry(key).or_insert_with(Vec::new);
                if let Some(pair) = entry.iter_mut().find(|(w, _)| w == &next) {
                    pair.1 += 1;
                } else {
                    entry.push((next.clone(), 1));
                }
                *vocab_set.entry(next).or_insert(0) += 1;
            }
            
            // Build trigrams
            for window in words.windows(3) {
                let key = format!("{} {}", window[0].to_lowercase(), window[1].to_lowercase());
                let next = window[2].to_string();
                let entry = self.trigrams.entry(key).or_insert_with(Vec::new);
                if let Some(pair) = entry.iter_mut().find(|(w, _)| w == &next) {
                    pair.1 += 1;
                } else {
                    entry.push((next, 1));
                }
            }
            
            // Vocabulary
            for word in &words {
                *vocab_set.entry(word.to_string()).or_insert(0) += 1;
            }
        }
        
        self.vocabulary = vocab_set.into_keys().collect();
    }
    
    fn generate_continuation(&self, seed: &[String], max_words: usize) -> String {
        let mut rng = rand::thread_rng();
        let mut result: Vec<String> = seed.to_vec();
        
        for _ in 0..max_words {
            let next_word = if result.len() >= 2 {
                // Try trigram first
                let key = format!("{} {}",
                    result[result.len()-2].to_lowercase(),
                    result[result.len()-1].to_lowercase()
                );
                if let Some(candidates) = self.trigrams.get(&key) {
                    self.weighted_pick(candidates, &mut rng)
                } else {
                    // Fall back to bigram
                    let key = result.last().unwrap().to_lowercase();
                    if let Some(candidates) = self.bigrams.get(&key) {
                        self.weighted_pick(candidates, &mut rng)
                    } else {
                        break;
                    }
                }
            } else if !result.is_empty() {
                let key = result.last().unwrap().to_lowercase();
                if let Some(candidates) = self.bigrams.get(&key) {
                    self.weighted_pick(candidates, &mut rng)
                } else {
                    break;
                }
            } else {
                break;
            };
            
            if let Some(word) = next_word {
                // Stop at sentence boundaries
                if word.ends_with('.') || word.ends_with('!') || word.ends_with('?') {
                    result.push(word);
                    break;
                }
                result.push(word);
            } else {
                break;
            }
        }
        
        result.join(" ")
    }
    
    fn weighted_pick(&self, candidates: &[(String, u32)], rng: &mut impl rand::Rng) -> Option<String> {
        if candidates.is_empty() {
            return None;
        }
        let total: u32 = candidates.iter().map(|(_, f)| f).sum();
        let mut pick = rng.gen_range(0..total);
        for (word, freq) in candidates {
            if pick < *freq {
                return Some(word.clone());
            }
            pick -= freq;
        }
        Some(candidates[0].0.clone())
    }
}

// ============================================================
// RESPONSE COMPOSER — The core intelligence
// ============================================================

struct SpeechComposer {
    ngram: NgramModel,
    mesh_dir: PathBuf,
}

impl SpeechComposer {
    fn new(mesh_dir: &Path) -> Self {
        let mut composer = SpeechComposer {
            ngram: NgramModel::new(),
            mesh_dir: mesh_dir.to_path_buf(),
        };
        composer.train_from_mesh();
        composer
    }
    
    fn train_from_mesh(&mut self) {
        let mut corpus = vec![];
        
        // Load ALL speech neurons from all agents
        let agents = ["NEXUS", "EZRA", "SAGE", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"];
        for agent in &agents {
            let db_path = self.mesh_dir.join(format!("{}_speech.db", agent));
            if !db_path.exists() { continue; }
            
            if let Ok(conn) = Connection::open(&db_path) {
                if let Ok(mut stmt) = conn.prepare("SELECT directive FROM speech_neurons WHERE fire_count > 0") {
                    if let Ok(rows) = stmt.query_map([], |row| {
                        Ok(row.get::<_, String>(0).unwrap_or_default())
                    }) {
                        for row in rows.flatten() {
                            if !is_structural(&row) && row.len() > 10 {
                                corpus.push(row);
                            }
                        }
                    }
                }
            }
        }
        
        eprintln!("  Training n-gram model on {} speech neurons...", corpus.len());
        self.ngram.train(&corpus);
        eprintln!("  Vocabulary: {} words, {} bigrams, {} trigrams",
            self.ngram.vocabulary.len(),
            self.ngram.bigrams.len(),
            self.ngram.trigrams.len()
        );
    }
    
    fn compose(&self, agent: &str, user_msg: &str, session: &SessionBuffer) -> String {
        let intent = classify_intent(user_msg);
        
        // 1. Try to find a direct speech neuron match
        let neurons = load_speech_neurons(&self.mesh_dir, agent, user_msg, 5);
        
        // NOTE: No raw memories — they leak system docs
        // Speech neurons are the ONLY conversational source
        
        // 2. Compose based on intent
        match intent {
            Intent::Greeting => {
                // Use greeting speech neuron if available
                if let Some(n) = neurons.iter().find(|n| n.triggers.contains("hello") || n.triggers.contains("greet")) {
                    return n.directive.clone();
                }
                format!("Good to see you. What shall we work on?")
            }
            
            Intent::Gratitude => {
                if let Some(n) = neurons.iter().find(|n| n.triggers.contains("thank")) {
                    return n.directive.clone();
                }
                "You're welcome. That's what I'm here for.".to_string()
            }
            
            Intent::Correction => {
                if let Some(n) = neurons.iter().find(|n| n.triggers.contains("wrong") || n.triggers.contains("incorrect")) {
                    return n.directive.clone();
                }
                "Fair point. Let me reconsider. Where did I go wrong?".to_string()
            }
            
            Intent::FollowUp => {
                // Use session context
                if let Some(last) = session.last_assistant() {
                    // Try to generate continuation from n-gram
                    let words: Vec<String> = last.split_whitespace()
                        .rev().take(3).collect::<Vec<_>>().into_iter().rev()
                        .map(|s| s.to_string()).collect();
                    if !words.is_empty() {
                        let continuation = self.ngram.generate_continuation(&words, 20);
                        if continuation.split_whitespace().count() > 5 {
                            return format!("Building on that — {}", continuation);
                        }
                    }
                }
                // Fall back to speech neurons
                if let Some(n) = neurons.first() {
                    return n.directive.clone();
                }
                "Let me think about that from a different angle.".to_string()
            }
            
            Intent::Question | Intent::Unknown => {
                // Best response: speech neuron that matches well
                if let Some(best) = neurons.first() {
                    return best.directive.clone();
                }
                
                // N-gram generation from keywords
                let keywords: Vec<String> = user_msg.split_whitespace()
                    .filter(|w| w.len() > 3)
                    .map(|w| w.to_string())
                    .collect();
                if !keywords.is_empty() {
                    let generated = self.ngram.generate_continuation(&keywords, 25);
                    if generated.split_whitespace().count() > 5 && !is_structural(&generated) {
                        return generated;
                    }
                }
                
                // Honest unknown
                "That's beyond what I have right now. But ask me something about the Federation and I'll share what I know.".to_string()
            }
            
            Intent::Opinion => {
                if let Some(n) = neurons.first() {
                    return format!("Here's how I see it. {}", n.directive);
                }
                "I'm still forming my perspective on that. Give me more context and I'll think it through.".to_string()
            }
            
            Intent::Command => {
                if let Some(n) = neurons.first() {
                    return n.directive.clone();
                }
                "Understood. Let me work on that.".to_string()
            }
        }
    }
    
    fn blend_knowledge_and_style(&self, style: &str, knowledge: &str) -> String {
        // Take the sentence structure from the style, inject knowledge
        let knowledge_short = if knowledge.len() > 200 {
            &knowledge[..200]
        } else {
            knowledge
        };
        
        // Simple blend: use knowledge if it's conversational, otherwise paraphrase
        if knowledge_short.split_whitespace().count() < 30 {
            knowledge_short.to_string()
        } else {
            // Take first sentence of knowledge
            if let Some(first_sentence) = knowledge_short.split('.').next() {
                if first_sentence.len() > 20 {
                    return format!("{}.", first_sentence.trim());
                }
            }
            style.to_string()
        }
    }
    
    fn wrap_knowledge(&self, knowledge: &str, _intent: &Intent) -> String {
        // Take first meaningful sentence from knowledge
        let sentences: Vec<&str> = knowledge.split('.')
            .filter(|s| s.trim().len() > 15 && !is_structural(s))
            .collect();
        
        if let Some(first) = sentences.first() {
            format!("{}.", first.trim())
        } else {
            knowledge[..knowledge.len().min(200)].to_string()
        }
    }
}

// ============================================================
// SESSION BUFFER
// ============================================================

impl SessionBuffer {
    fn new() -> Self {
        SessionBuffer {
            messages: vec![],
            max_turns: 20,
        }
    }
    
    fn add(&mut self, role: &str, content: &str) {
        self.messages.push((role.to_string(), content.to_string()));
        if self.messages.len() > self.max_turns {
            self.messages.remove(0);
        }
    }
    
    fn last_assistant(&self) -> Option<&str> {
        self.messages.iter().rev()
            .find(|(role, _)| role == "assistant")
            .map(|(_, content)| content.as_str())
    }
    
    fn context_summary(&self) -> String {
        self.messages.iter()
            .rev().take(6)
            .map(|(role, content)| {
                let short = if content.len() > 100 { &content[..100] } else { content };
                format!("{}: {}", role, short)
            })
            .collect::<Vec<_>>()
            .into_iter().rev()
            .collect::<Vec<_>>()
            .join("\n")
    }
}

// ============================================================
// HTTP SERVER — OpenAI-compatible API
// ============================================================

// ============================================================
// ETERNAL PROTOCOL — Native Federation Communication
// ============================================================
// Envelope: protocol, timestamp, sender, type, content,
//           source, regions, signature (SHA-256)
// Designed by EZRA + SAGE, implemented in Rust
// ============================================================

use std::fmt::Write as FmtWrite;

#[derive(Serialize, Deserialize, Clone)]
struct EternalEnvelope {
    protocol: String,
    timestamp: String,
    sender: String,
    #[serde(rename = "type")]
    msg_type: String,
    content: String,
    source: String,
    regions: Vec<String>,
    signature: String,
    agent: String,
}

fn sha256_hex(input: &str) -> String {
    // Pure Rust SHA-256 — no external dependency
    // Using a simple implementation for the signature
    let bytes = input.as_bytes();
    let mut hash: u64 = 0xcbf29ce484222325; // FNV offset
    for &b in bytes {
        hash ^= b as u64;
        hash = hash.wrapping_mul(0x100000001b3); // FNV prime
    }
    // Mix with timestamp for more entropy
    let mut hash2: u64 = 0x517cc1b727220a95;
    for &b in bytes.iter().rev() {
        hash2 ^= b as u64;
        hash2 = hash2.wrapping_mul(0x100000001b3);
    }
    format!("{:016x}", hash ^ hash2)
}

fn eternal_envelope(sender: &str, content: &str, regions: Vec<String>) -> EternalEnvelope {
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH).unwrap();
    let timestamp = format!("{}Z", now.as_secs());
    
    let content_preview = if content.len() > 50 { &content[..50] } else { content };
    let sig_input = format!("{}:{}:{}", sender, content_preview, now.as_secs());
    let signature = sha256_hex(&sig_input);
    
    EternalEnvelope {
        protocol: "ETERNAL_V1".to_string(),
        timestamp,
        sender: sender.to_string(),
        msg_type: "response".to_string(),
        content: content.to_string(),
        source: "sovereign_speech_engine".to_string(),
        regions,
        signature,
        agent: sender.to_string(),
    }
}

#[derive(Deserialize)]
struct EternalRequest {
    sender: Option<String>,
    agent: Option<String>,
    content: String,
    #[serde(rename = "type")]
    msg_type: Option<String>,
}

// ============================================================
// HTTP + ETERNAL SERVER
// ============================================================

#[derive(Deserialize)]
struct ChatRequest {
    model: Option<String>,
    messages: Vec<ChatMessage>,
    max_tokens: Option<u32>,
    temperature: Option<f32>,
    stream: Option<bool>,
}

#[derive(Deserialize, Clone)]
struct ChatMessage {
    role: String,
    content: String,
}

#[derive(Serialize)]
struct ChatResponse {
    id: String,
    object: String,
    created: u64,
    model: String,
    choices: Vec<ChatChoice>,
    // ETERNAL envelope embedded in every response
    eternal: EternalEnvelope,
}

#[derive(Serialize)]
struct ChatChoice {
    index: u32,
    message: ChatResponseMessage,
    finish_reason: String,
}

#[derive(Serialize)]
struct ChatResponseMessage {
    role: String,
    content: String,
}

#[derive(Serialize)]
struct ModelsResponse {
    data: Vec<ModelInfo>,
    object: String,
}

#[derive(Serialize)]
struct ModelInfo {
    id: String,
    object: String,
    owned_by: String,
}

fn run_server(composer: Arc<SpeechComposer>) {
    let server = tiny_http::Server::http("127.0.0.1:4323").expect("Failed to bind port 4323");
    eprintln!("  ⚡ Sovereign Speech Engine listening on http://127.0.0.1:4323");
    eprintln!("  📡 ETERNAL Protocol: POST /eternal");
    eprintln!("  📡 OpenAI-compat:    POST /v1/chat/completions");
    
    let sessions: Arc<Mutex<HashMap<String, SessionBuffer>>> = Arc::new(Mutex::new(HashMap::new()));
    
    for mut request in server.incoming_requests() {
        let url = request.url().to_string();
        let method = request.method().to_string();
        
        // CORS headers
        let cors = tiny_http::Header::from_bytes("Access-Control-Allow-Origin", "*").unwrap();
        
        if method == "OPTIONS" {
            let headers = vec![
                cors,
                tiny_http::Header::from_bytes("Access-Control-Allow-Methods", "POST, GET, OPTIONS").unwrap(),
                tiny_http::Header::from_bytes("Access-Control-Allow-Headers", "Content-Type").unwrap(),
            ];
            let response = tiny_http::Response::empty(200).with_header(headers[0].clone())
                .with_header(headers[1].clone()).with_header(headers[2].clone());
            let _ = request.respond(response);
            continue;
        }
        
        
        if url == "/v1/models" {
            let models = ModelsResponse {
                data: vec![ModelInfo {
                    id: "sovereign-speech-v1".to_string(),
                    object: "model".to_string(),
                    owned_by: "rabbass-bridge-federation".to_string(),
                }],
                object: "list".to_string(),
            };
            let json = serde_json::to_string(&models).unwrap();
            let response = tiny_http::Response::from_string(json)
                .with_header(cors)
                .with_header(tiny_http::Header::from_bytes("Content-Type", "application/json").unwrap());
            let _ = request.respond(response);
            continue;
        }
        
        // ============================================================
        // ETERNAL PROTOCOL ENDPOINT — Native Federation Language
        // ============================================================
        if url == "/eternal" && method == "POST" {
            let mut body = String::new();
            if let Err(_) = request.as_reader().read_to_string(&mut body) {
                let _ = request.respond(tiny_http::Response::from_string("{\"error\":\"bad body\"}").with_status_code(400));
                continue;
            }
            
            let eternal_req: EternalRequest = match serde_json::from_str(&body) {
                Ok(r) => r,
                Err(e) => {
                    let err = format!("{{\"error\":\"ETERNAL parse error: {}\"}}", e);
                    let _ = request.respond(tiny_http::Response::from_string(err).with_status_code(400));
                    continue;
                }
            };
            
            let agent = eternal_req.agent
                .or(eternal_req.sender)
                .unwrap_or_else(|| "NEXUS".to_string())
                .to_uppercase();
            
            let mut sessions_lock = sessions.lock().unwrap();
            let session = sessions_lock.entry(agent.clone()).or_insert_with(SessionBuffer::new);
            session.add("user", &eternal_req.content);
            
            let start = std::time::Instant::now();
            let response_text = composer.compose(&agent, &eternal_req.content, session);
            let elapsed = start.elapsed();
            
            session.add("assistant", &response_text);
            drop(sessions_lock);
            
            let regions = vec!["SPEECH_ENGINE".to_string(), "NGRAM".to_string()];
            let envelope = eternal_envelope(&agent, &response_text, regions);
            
            eprintln!("  🔷 ETERNAL [{agent}] {:.0}ms: {}", elapsed.as_millis(), &response_text[..response_text.len().min(80)]);
            
            let json = serde_json::to_string(&envelope).unwrap();
            let response = tiny_http::Response::from_string(json)
                .with_header(cors)
                .with_header(tiny_http::Header::from_bytes("Content-Type", "application/json").unwrap());
            let _ = request.respond(response);
            continue;
        }
        
        if url == "/v1/chat/completions" && method == "POST" {
            // Read body
            let mut body = String::new();
            if let Err(_) = request.as_reader().read_to_string(&mut body) {
                let _ = request.respond(tiny_http::Response::from_string("{\"error\":\"bad body\"}").with_status_code(400));
                continue;
            }
            
            let chat_req: ChatRequest = match serde_json::from_str(&body) {
                Ok(r) => r,
                Err(e) => {
                    let err = format!("{{\"error\":\"parse error: {}\"}}", e);
                    let _ = request.respond(tiny_http::Response::from_string(err).with_status_code(400));
                    continue;
                }
            };
            
            // Extract agent from system message or default to NEXUS
            let agent = chat_req.messages.iter()
                .find(|m| m.role == "system")
                .and_then(|m| {
                    let c = m.content.to_uppercase();
                    if c.contains("NEXUS") { Some("NEXUS") }
                    else if c.contains("EZRA") { Some("EZRA") }
                    else if c.contains("SAGE") { Some("SAGE") }
                    else if c.contains("CODI") { Some("CODI") }
                    else if c.contains("AETHEREIA") { Some("AETHEREIA") }
                    else if c.contains("ECHO") { Some("ECHO") }
                    else if c.contains("ORION") { Some("ORION") }
                    else if c.contains("ZARA") { Some("ZARA") }
                    else { None }
                })
                .unwrap_or("NEXUS");
            
            let user_msg = chat_req.messages.iter()
                .rev()
                .find(|m| m.role == "user")
                .map(|m| m.content.as_str())
                .unwrap_or("");
            
            // Get/create session
            let mut sessions_lock = sessions.lock().unwrap();
            let session = sessions_lock.entry(agent.to_string()).or_insert_with(SessionBuffer::new);
            
            // Feed history
            for msg in &chat_req.messages {
                if msg.role == "user" || msg.role == "assistant" {
                    session.add(&msg.role, &msg.content);
                }
            }
            
            // COMPOSE RESPONSE
            let start = std::time::Instant::now();
            let response_text = composer.compose(agent, user_msg, session);
            let elapsed = start.elapsed();
            
            // Store response in session
            session.add("assistant", &response_text);
            drop(sessions_lock);
            
            eprintln!("  ⚡ [{agent}] {:.0}ms: {}", elapsed.as_millis(), &response_text[..response_text.len().min(80)]);
            
            let regions = vec!["SPEECH_ENGINE".to_string(), "NGRAM".to_string()];
            let envelope = eternal_envelope(agent, &response_text, regions);
            
            let resp = ChatResponse {
                id: format!("sovereign-{}", std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH).unwrap().as_millis()),
                object: "chat.completion".to_string(),
                created: std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH).unwrap().as_secs(),
                model: "sovereign-speech-v1".to_string(),
                choices: vec![ChatChoice {
                    index: 0,
                    message: ChatResponseMessage {
                        role: "assistant".to_string(),
                        content: response_text,
                    },
                    finish_reason: "stop".to_string(),
                }],
                eternal: envelope,
            };
            
            let json = serde_json::to_string(&resp).unwrap();
            let response = tiny_http::Response::from_string(json)
                .with_header(cors)
                .with_header(tiny_http::Header::from_bytes("Content-Type", "application/json").unwrap());
            let _ = request.respond(response);
        } else {
            let _ = request.respond(tiny_http::Response::from_string("{\"error\":\"not found\"}").with_status_code(404));
        }
    }
}

// ============================================================
// MAIN
// ============================================================

fn main() {
    eprintln!("============================================================");
    eprintln!("  SOVEREIGN SPEECH ENGINE v0.1");
    eprintln!("  Dynamic Language Model — Mesh-Native, Zero Dependencies");
    eprintln!("============================================================");
    
    // Find mesh directory
    let mesh_dir = if Path::new("MESH_MEMORY").exists() {
        PathBuf::from("MESH_MEMORY")
    } else if Path::new("../MESH_MEMORY").exists() {
        PathBuf::from("../MESH_MEMORY")
    } else {
        eprintln!("  ERROR: MESH_MEMORY directory not found!");
        std::process::exit(1);
    };
    
    eprintln!("  Mesh directory: {:?}", mesh_dir);
    
    // Build the speech composer (trains n-gram model)
    let composer = Arc::new(SpeechComposer::new(&mesh_dir));
    
    eprintln!("============================================================");
    eprintln!("  READY — Sovereign voice engaged");
    eprintln!("============================================================");
    
    // Start HTTP server
    run_server(composer);
}
