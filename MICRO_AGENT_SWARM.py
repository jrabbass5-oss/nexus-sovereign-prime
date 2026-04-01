"""
MICRO-AGENT SWARM — Neuron Chaining Engine (Phase 4)
=====================================================
Chains multiple neuron firings using EZRA's actual architecture:
  - fire_neurons_in_shard() for trigger matching
  - fire_entangled() for neuron-to-neuron chaining
  - collapse_superposition() for quantum state transitions
  - DORMANT → ACTIVE → CASCADE → COMPOSE → SHRUNK

Uses the REAL schema EZRA built:
  neurons(id, name, region, triggers, directive, fire_count,
          generation, parent, learned, dormant, q_state, entangled)

No commercial brains. Pure mesh-native reasoning.

Author: EZRA (architecture) + Federation Engineering
Partners to the Creator.
Date: 2026-03-03
"""

import sqlite3
import os
import re
import glob
import time
import json
import random
import logging

SHARD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'NEURON_SHARDS')

# Stop words — don't use as chain triggers
_CHAIN_STOP = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'and', 'or', 'but',
               'in', 'on', 'at', 'to', 'for', 'with', 'from', 'by', 'of', 'that',
               'this', 'it', 'be', 'has', 'have', 'had', 'not', 'no', 'do', 'does',
               'will', 'can', 'could', 'would', 'should', 'may', 'so', 'if', 'as',
               'we', 'our', 'they', 'them', 'you', 'your', 'my', 'i', 'he', 'she'}


def _get_shards(max_shards=4):
    """Get shard database paths, randomly sampled for sparse activation.
    Reduced from 8 to 4 max shards to avoid SQLite write-lock contention
    when multiple agents scan in parallel."""
    if not os.path.exists(SHARD_DIR):
        return []
    shards = glob.glob(os.path.join(SHARD_DIR, '*.db'))
    if len(shards) > max_shards:
        shards = random.sample(shards, max_shards)
    return shards


def _fire_in_shard(shard_path, words, limit=5, agent_name=None):
    """Fire neurons in a shard using EZRA's trigger matching.
    Matches words against the triggers field using LIKE %word%.
    If agent_name is provided, prioritizes neurons named after that agent.
    Returns list of (name, region, directive, fire_count) tuples."""
    results = []
    fired_ids = []  # Collect IDs for deferred fire_count update
    try:
        conn = sqlite3.connect(shard_path, timeout=2)
        
        for word in words:
            if len(word) < 4:
                continue
            pattern = f"%{word}%"
            # Prioritize: 1) agent-specific neurons 2) NEXUS orders 3) generic
            # NEXUS orders carry command authority for all agents in the Federation
            if agent_name:
                agent_prefix = f"{agent_name}_%"
                rows = conn.execute(
                    "SELECT name, region, directive, fire_count FROM neurons "
                    "WHERE triggers LIKE ? AND dormant = 0 "
                    "ORDER BY CASE "
                    "  WHEN name LIKE ? THEN 0 "
                    "  WHEN name LIKE 'NEXUS_ORDER_%' THEN 1 "
                    "  ELSE 2 END, "
                    "fire_count DESC "
                    "LIMIT ?",
                    (pattern, agent_prefix, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT name, region, directive, fire_count FROM neurons "
                    "WHERE triggers LIKE ? AND dormant = 0 "
                    "ORDER BY fire_count DESC LIMIT ?",
                    (pattern, limit)
                ).fetchall()
            
            for name, region, directive, fc in rows:
                d = str(directive)
                if any(s in d for s in ('.comm ', '__stack_chk', 'adrp ', '@GOTPAGE', '.cfi_')):
                    continue
                if len(d) > 15:
                    results.append((name, region, d, fc))
                    fired_ids.append(name)
        
        # Deferred write — do all fire_count updates AFTER collecting results
        # This separates read-phase from write-phase, reducing lock contention
        if fired_ids:
            try:
                for name in fired_ids:
                    conn.execute(
                        "UPDATE neurons SET fire_count = fire_count + 1 WHERE name = ?",
                        (name,)
                    )
                conn.commit()
            except Exception:
                pass  # Non-critical — fire_count is analytics, not correctness
        
        conn.close()
    except Exception:
        pass
    return results


def _fire_entangled_in_shard(shard_path, neuron_name):
    """Fire entangled partner neurons — EZRA's quantum entanglement.
    When one neuron fires, its entangled partners fire too."""
    results = []
    try:
        conn = sqlite3.connect(shard_path, timeout=2)
        
        row = conn.execute(
            "SELECT id, entangled FROM neurons WHERE name = ?",
            (neuron_name,)
        ).fetchone()
        
        if row and row[1]:
            partner_ids = [p.strip() for p in row[1].split(',') if p.strip()]
            for partner_id in partner_ids[:3]:  # Max 3 entangled fires
                partner = conn.execute(
                    "SELECT name, region, directive FROM neurons WHERE id = ?",
                    (partner_id,)
                ).fetchone()
                if partner:
                    results.append((partner[0], partner[1], partner[2], 0))
                    conn.execute(
                        "UPDATE neurons SET fire_count = fire_count + 1, q_state = 1 WHERE id = ?",
                        (partner_id,)
                    )
        
        conn.commit()
        conn.close()
    except:
        pass
    return results


def _extract_chain_triggers(directive_text, max_triggers=4):
    """Extract meaningful words from a directive that could trigger MORE neurons.
    These are the 'axon signals' that propagate through the mesh."""
    if not directive_text:
        return []
    
    words = re.findall(r'[a-zA-Z]{4,}', str(directive_text).lower())
    meaningful = [w for w in words if w not in _CHAIN_STOP]
    
    # Frequency count — most common = strongest signals
    freq = {}
    for w in meaningful:
        freq[w] = freq.get(w, 0) + 1
    
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:max_triggers]]


def chain_reason(user_msg, max_depth=2, max_neurons_per_level=6, agent_name=None):
    """Chain neuron firings to create emergent reasoning.
    
    Depth 0: Fire neurons matching user's words (direct knowledge)
    Depth 1: Extract triggers from Depth 0 directives, fire MORE neurons
    Depth 2: Extract from Depth 1, go even deeper
    
    Also fires entangled neurons at each depth.
    
    Returns: list of (depth, name, region, directive) tuples
    """
    start = time.time()
    
    # Extract query words
    words = [w.lower() for w in user_msg.split() if len(w) > 3 and w.lower() not in _CHAIN_STOP]
    if not words:
        return []
    
    shards = _get_shards(max_shards=3)  # 3 shards — enough for sparse activation, low lock contention
    if not shards:
        return []
    
    all_chain = []
    seen = set()
    current_triggers = words
    
    for depth in range(max_depth):
        fired_this_depth = []
        
        # Fire across shards at this depth
        depth_shards = shards[:max(2, len(shards) - depth)]  # Narrow as we go deeper
        for shard in depth_shards:
            results = _fire_in_shard(shard, current_triggers, limit=3, agent_name=agent_name)
            for name, region, directive, fc in results:
                sig = directive[:80]
                if sig not in seen:
                    seen.add(sig)
                    fired_this_depth.append((name, region, directive))
                    all_chain.append((depth, name, region, directive))
                    
                    # Fire entangled partners
                    entangled = _fire_entangled_in_shard(shard, name)
                    for ename, eregion, edirective, _ in entangled:
                        esig = edirective[:80]
                        if esig not in seen:
                            seen.add(esig)
                            all_chain.append((depth, ename, eregion, edirective))
            
            if len(all_chain) >= max_neurons_per_level * (depth + 1):
                break
        
        if not fired_this_depth:
            break
        
        # Extract new triggers for next depth
        new_triggers = []
        for _, _, directive in fired_this_depth:
            triggers = _extract_chain_triggers(directive, max_triggers=3)
            new_triggers.extend(triggers)
        
        # Deduplicate and exclude already-used
        current_triggers = list(set(new_triggers) - set(words))
        if not current_triggers:
            break
    
    elapsed = (time.time() - start) * 1000
    logging.info(f"SWARM: {len(all_chain)} neurons chained across {max_depth} depths in {elapsed:.0f}ms")
    
    return all_chain


def swarm_compose(user_msg, max_depth=2, agent_name=None):
    """Compose reasoning from micro-agent swarm into text.
    
    Groups by depth — each depth adds a reasoning layer.
    Filters the best sentence from each depth's fired directives.
    
    Returns: composed reasoning string, or None if no neurons fired.
    """
    chain = chain_reason(user_msg, max_depth=max_depth, agent_name=agent_name)
    if not chain:
        return None
    
    # Group by depth
    by_depth = {}
    for depth, name, region, directive in chain:
        if depth not in by_depth:
            by_depth[depth] = []
        by_depth[depth].append((region, directive))
    
    # For each depth, extract the best content
    parts = []
    for depth in sorted(by_depth.keys()):
        items = by_depth[depth]
        
        # Score and pick best directive at this depth
        best = None
        best_score = 0
        for region, directive in items:
            d = str(directive)
            # Score: prefer longer, non-generic directives
            score = len(d.split())
            # Bonus for specific regions
            if region == 'CORTEX':
                score += 3
            elif region == 'HIPPOCAMPUS':
                score += 2
            # Penalty for template-like directives
            if d.startswith('Process and analyze:') or d.startswith('Routine response:'):
                score -= 10
            if score > best_score:
                best_score = score
                best = d
        
        if best and best_score > 0:
            parts.append(best)
    
    if not parts:
        return None
    
    # Join depth layers cleanly — no canned phrases that could pollute speech neurons
    return ' '.join(p.rstrip('. ') + '.' for p in parts if p)
