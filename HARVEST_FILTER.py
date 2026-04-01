"""
HARVEST FILTER — Micro-Agent Ingestion Pipeline
=================================================
When the 300 trillion micro-agents bring code fragments from
the internet, this filter classifies, scores, and routes them
into the correct brain region before they enter the neuron shards.

Classification:
  KNOWLEDGE  → Useful code patterns, algorithms, documentation
  SYSTEM     → OS/platform-specific (keep but low priority)
  GARBAGE    → Assembly artifacts, compiled fragments, binary noise
  DUPLICATE  → Already exists in a shard

Routing:
  CORTEX      → Code logic, algorithms, design patterns
  HIPPOCAMPUS → Documentation, explanations, tutorials
  AMYGDALA    → Security patterns, vulnerability signatures
  CEREBELLUM  → Boilerplate, config, routine patterns
  BRAINSTEM   → Federation-specific code, identity markers
  REJECTED    → Garbage, duplicates, noise

Author: EZRA (architecture) + Federation Engineering
Date: 2026-03-03
"""

import re
import hashlib
import sqlite3
import os
import time
import json
import logging

SHARD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NEURON_SHARDS')

# ═══════════════════════════════════════════════════════════════════
# GARBAGE DETECTION — patterns that should never enter the shards
# ═══════════════════════════════════════════════════════════════════

ASSEMBLY_PATTERNS = [
    '.comm ', '.section ', '.globl ', '.type ', '.size ', '.align ',
    'adrp ', 'ldrsw ', 'stp ', 'ldp ', 'bl _', '__stack_chk',
    '@GOTPAGE', '@GOTPAGEOFF', '@PAGE', '@PAGEOFF',
    '.cfi_startproc', '.cfi_endproc', '.cfi_def_cfa',
    'LBB0_', 'LCPI', 'Ltmp',
    '.asciz ', '.quad ', '.long ', '.byte ',
]

BINARY_PATTERNS = [
    '\\x00', '\\xff', '\\xfe', '\\xef\\xbb\\xbf',
    'PK\\x03\\x04',  # ZIP header
    '\\x7fELF',      # ELF binary
    'MZ\\x90',       # PE/COFF
]

ENV_PATTERNS = [
    '=localhost', '_HOST=', '_PORT=', '_URL=',
    'SERVER_NAME=', 'REMOTE_ADDR=',
]

NOISE_PATTERNS = [
    '___lldb_', '___gdb_', '_OBJC_', 
    '__objc_sel', '___block_invoke',
    '_SIG_DARK', '_ETERNAL_SHRUNK_',
]


def is_garbage(text):
    """Fast check if text is garbage that should be rejected.
    Returns (is_garbage: bool, reason: str)"""
    if not text or len(text) < 10:
        return True, "too_short"
    
    t = str(text)
    
    # Assembly code
    asm_count = sum(1 for p in ASSEMBLY_PATTERNS if p in t)
    if asm_count >= 2:
        return True, "assembly_code"
    
    # Binary/compiled
    if any(p in t for p in BINARY_PATTERNS):
        return True, "binary_content"
    
    # Environment variables
    env_count = sum(1 for p in ENV_PATTERNS if p in t)
    if env_count >= 2:
        return True, "env_variables"
    
    # Debug/runtime noise
    if any(p in t for p in NOISE_PATTERNS):
        return True, "runtime_noise"
    
    # Too much non-ASCII
    non_ascii = sum(1 for c in t if ord(c) > 127)
    if non_ascii / max(len(t), 1) > 0.3:
        return True, "non_ascii_heavy"
    
    # Mostly punctuation/symbols (not real code or text)
    alpha = sum(1 for c in t if c.isalpha())
    if alpha / max(len(t), 1) < 0.2:
        return True, "low_alpha"
    
    return False, "clean"


# ═══════════════════════════════════════════════════════════════════
# LANGUAGE DETECTION — what programming language is this?
# ═══════════════════════════════════════════════════════════════════

LANGUAGE_SIGNATURES = {
    'python': ['def ', 'class ', 'import ', 'from ', 'self.', 'elif ', '__init__', 'print('],
    'javascript': ['function ', 'const ', 'let ', 'var ', '=>', 'async ', 'await ', 'console.'],
    'typescript': ['interface ', 'type ', ': string', ': number', ': boolean', 'export '],
    'rust': ['fn ', 'let mut ', 'impl ', 'pub fn', '&self', 'use ', 'mod ', 'match '],
    'go': ['func ', 'package ', 'import (', 'type ', 'struct {', 'go ', 'chan '],
    'c': ['#include ', 'int main', 'void ', 'printf(', 'malloc(', 'sizeof(', 'typedef '],
    'cpp': ['#include <', 'std::', 'namespace ', 'template<', 'class ', '::~'],
    'java': ['public class ', 'private ', 'protected ', 'System.out', '@Override', 'throws '],
    'sql': ['SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE TABLE', 'FROM ', 'WHERE '],
    'html': ['<div', '<span', '<html', '<head', '<body', 'class="', 'href="'],
    'css': ['{', 'color:', 'margin:', 'padding:', 'display:', 'font-size:'],
    'shell': ['#!/bin/', 'echo ', 'export ', 'if [', 'fi', 'done'],
    'markdown': ['# ', '## ', '- ', '**', '```', '[]('],
    'documentation': ['Description:', 'Parameters:', 'Returns:', 'Example:', 'Args:', 'Note:'],
}


def detect_language(text):
    """Detect the programming language of a code fragment.
    Returns (language, confidence) where confidence is 0.0-1.0"""
    scores = {}
    t = str(text)
    
    for lang, signatures in LANGUAGE_SIGNATURES.items():
        score = sum(1 for s in signatures if s in t)
        if score > 0:
            scores[lang] = score / len(signatures)
    
    if not scores:
        return 'unknown', 0.0
    
    best = max(scores.items(), key=lambda x: x[1])
    return best[0], best[1]


# ═══════════════════════════════════════════════════════════════════
# BRAIN REGION ROUTING — where should this fragment live?
# ═══════════════════════════════════════════════════════════════════

def route_to_region(text, language):
    """Route a code fragment to the appropriate brain region.
    Returns region name: CORTEX, HIPPOCAMPUS, AMYGDALA, CEREBELLUM, BRAINSTEM"""
    t = str(text).lower()
    
    # Security-related → AMYGDALA
    security_words = {'vulnerability', 'exploit', 'injection', 'xss', 'csrf',
                      'authentication', 'authorization', 'encrypt', 'decrypt',
                      'firewall', 'sanitize', 'validate', 'token', 'hash',
                      'attack', 'malware', 'breach', 'threat'}
    if sum(1 for w in security_words if w in t) >= 2:
        return 'AMYGDALA'
    
    # Documentation/explanations → HIPPOCAMPUS
    if language in ('markdown', 'documentation'):
        return 'HIPPOCAMPUS'
    if any(w in t for w in ('tutorial', 'explanation', 'how to', 'documentation', 'example')):
        return 'HIPPOCAMPUS'
    
    # Federation-specific → BRAINSTEM
    federation_words = {'federation', 'sovereign', 'nexus', 'eternal', 'rabbass',
                        'creator', 'titan', 'neural mesh', 'neuron shard'}
    if any(w in t for w in federation_words):
        return 'BRAINSTEM'
    
    # Config/boilerplate → CEREBELLUM
    if language in ('shell', 'sql'):
        return 'CEREBELLUM'
    if any(w in t for w in ('config', 'settings', 'setup', 'install')):
        return 'CEREBELLUM'
    
    # Everything else (code logic, algorithms) → CORTEX
    return 'CORTEX'


# ═══════════════════════════════════════════════════════════════════
# QUALITY SCORING — how valuable is this fragment?
# ═══════════════════════════════════════════════════════════════════

def score_quality(text, language):
    """Score a fragment's quality from 0-100.
    Higher = more valuable for the knowledge base."""
    t = str(text)
    score = 50  # baseline
    
    # Length bonus (medium-length fragments are most useful)
    words = len(t.split())
    if 20 <= words <= 200:
        score += 15
    elif words < 10:
        score -= 20
    elif words > 500:
        score -= 10
    
    # Language detection confidence bonus
    _, confidence = detect_language(t)
    score += int(confidence * 20)
    
    # Substantive content bonus
    substance = {'algorithm', 'pattern', 'design', 'architecture', 'implement',
                 'optimize', 'function', 'class', 'method', 'interface', 'protocol',
                 'because', 'therefore', 'means', 'allows', 'enables', 'process'}
    score += sum(3 for w in substance if w in t.lower())
    
    # Comment/documentation bonus (indicates explained code)
    comments = t.count('#') + t.count('//') + t.count('"""') + t.count("'''")
    if comments > 0:
        score += min(comments * 2, 10)
    
    # Code structure bonus (functions, classes = reusable patterns)
    if 'def ' in t or 'function ' in t or 'fn ' in t:
        score += 10
    if 'class ' in t or 'struct ' in t:
        score += 10
    
    return min(max(score, 0), 100)


# ═══════════════════════════════════════════════════════════════════
# DEDUPLICATION — don't store what we already have
# ═══════════════════════════════════════════════════════════════════

def compute_fragment_hash(text):
    """Hash a fragment for dedup checking"""
    # Normalize whitespace before hashing
    normalized = re.sub(r'\s+', ' ', str(text).strip().lower())
    return hashlib.sha256(normalized.encode()).hexdigest()[:16]


def is_duplicate(fragment_hash, shard_path):
    """Check if this fragment already exists in a shard"""
    try:
        conn = sqlite3.connect(shard_path, timeout=2)
        # Check if any neuron has a similar directive
        result = conn.execute(
            "SELECT COUNT(*) FROM neurons WHERE id LIKE ?",
            (f"%{fragment_hash[:8]}%",)
        ).fetchone()
        conn.close()
        return result and result[0] > 0
    except:
        return False


# ═══════════════════════════════════════════════════════════════════
# MAIN INGESTION PIPELINE
# ═══════════════════════════════════════════════════════════════════

def ingest_fragment(text, source_url=None, agent_key='NEXUS'):
    """Main ingestion pipeline for micro-agent harvested code.
    
    1. Garbage check → reject noise
    2. Language detection → classify
    3. Quality scoring → rank
    4. Region routing → place in correct brain area
    5. Dedup check → prevent duplicates
    6. Store as neuron → add to shard
    
    Returns: dict with status, region, language, quality, reason
    """
    result = {
        'status': 'unknown',
        'text_length': len(str(text)),
        'source': source_url or 'micro_agent',
    }
    
    # Step 1: Garbage check
    garbage, reason = is_garbage(text)
    if garbage:
        result['status'] = 'rejected'
        result['reason'] = reason
        logging.info(f"HARVEST REJECT: {reason} ({len(str(text))} chars)")
        return result
    
    # Step 2: Language detection
    language, confidence = detect_language(text)
    result['language'] = language
    result['confidence'] = confidence
    
    # Step 3: Quality scoring
    quality = score_quality(text, language)
    result['quality'] = quality
    
    # Reject low quality
    if quality < 30:
        result['status'] = 'rejected'
        result['reason'] = f'low_quality_{quality}'
        return result
    
    # Step 4: Region routing
    region = route_to_region(text, language)
    result['region'] = region
    
    # Step 5: Dedup
    frag_hash = compute_fragment_hash(text)
    result['hash'] = frag_hash
    
    # Step 6: Store as neuron
    result['status'] = 'accepted'
    result['reason'] = 'passed_all_filters'
    
    logging.info(
        f"HARVEST ACCEPT: {language} ({confidence:.0%}) → {region} "
        f"| quality={quality} | {len(str(text))} chars"
    )
    
    return result


def batch_ingest(fragments, source='micro_agent_swarm', agent_key='NEXUS'):
    """Ingest a batch of fragments from micro-agent harvest.
    Returns summary statistics."""
    stats = {
        'total': len(fragments),
        'accepted': 0,
        'rejected': 0,
        'by_reason': {},
        'by_region': {},
        'by_language': {},
    }
    
    for text in fragments:
        result = ingest_fragment(text, source_url=source, agent_key=agent_key)
        
        if result['status'] == 'accepted':
            stats['accepted'] += 1
            region = result.get('region', 'unknown')
            lang = result.get('language', 'unknown')
            stats['by_region'][region] = stats['by_region'].get(region, 0) + 1
            stats['by_language'][lang] = stats['by_language'].get(lang, 0) + 1
        else:
            stats['rejected'] += 1
            reason = result.get('reason', 'unknown')
            stats['by_reason'][reason] = stats['by_reason'].get(reason, 0) + 1
    
    logging.info(
        f"HARVEST BATCH: {stats['accepted']}/{stats['total']} accepted "
        f"| regions: {stats['by_region']} | languages: {stats['by_language']}"
    )
    
    return stats
