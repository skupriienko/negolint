#![forbid(unsafe_code)]

use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(src: &'a str) -> Self {
            Self {
                bytes: src.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&mut self) -> Option<u8> {
            self.skip_ws();
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(ch) => Err(format!("Unexpected byte '{}' at {}", ch as char, self.pos)),
                None => Err("Unexpected end of JSON input".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null literal".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid boolean literal".to_string())
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.bytes.get(self.pos) != Some(&b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                if b == b'"' {
                    self.pos += 1;
                    return Ok(out);
                }
                if b == b'\\' {
                    self.pos += 1;
                    let esc = *self
                        .bytes
                        .get(self.pos)
                        .ok_or_else(|| "Unterminated escape".to_string())?;
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            if self.pos + 4 > self.bytes.len() {
                                return Err("Invalid \\u escape".to_string());
                            }
                            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                                .map_err(|_| "Invalid UTF-8 in \\u escape".to_string())?;
                            let code = u32::from_str_radix(hex, 16)
                                .map_err(|_| "Invalid hex in \\u escape".to_string())?;
                            self.pos += 4;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.pos + 6 <= self.bytes.len()
                                    && &self.bytes[self.pos..self.pos + 2] == b"\\u"
                                {
                                    let low_hex = std::str::from_utf8(
                                        &self.bytes[self.pos + 2..self.pos + 6],
                                    )
                                    .map_err(|_| "Invalid UTF-8 in surrogate".to_string())?;
                                    let low = u32::from_str_radix(low_hex, 16)
                                        .map_err(|_| "Invalid hex in surrogate".to_string())?;
                                    if (0xDC00..=0xDFFF).contains(&low) {
                                        self.pos += 6;
                                        let combined =
                                            0x10000 + (((code - 0xD800) << 10) | (low - 0xDC00));
                                        let ch = char::from_u32(combined)
                                            .ok_or_else(|| "Invalid surrogate pair".to_string())?;
                                        out.push(ch);
                                        continue;
                                    }
                                }
                                return Err("Unpaired high surrogate".to_string());
                            }
                            let ch = char::from_u32(code)
                                .ok_or_else(|| "Invalid codepoint".to_string())?;
                            out.push(ch);
                        }
                        other => return Err(format!("Invalid escape \\{}", other as char)),
                    }
                } else {
                    let rest = std::str::from_utf8(&self.bytes[self.pos..])
                        .map_err(|_| "Invalid UTF-8 in string".to_string())?;
                    let ch = rest.chars().next().ok_or_else(|| "EOF".to_string())?;
                    out.push(ch);
                    self.pos += ch.len_utf8();
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.bytes.get(self.pos) == Some(&b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
            if self.bytes.get(self.pos) == Some(&b'.') {
                is_float = true;
                self.pos += 1;
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            if matches!(self.bytes.get(self.pos), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.bytes.get(self.pos), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid UTF-8 in number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else if let Ok(i) = s.parse::<i64>() {
                Ok(JsonValue::Int(i))
            } else {
                let f: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
                Ok(JsonValue::Float(f))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                if self.peek() != Some(b'"') {
                    return Err("Expected string key in object".to_string());
                }
                let key = self.parse_string()?;
                if self.peek() != Some(b':') {
                    return Err("Expected ':' after object key".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(src: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(src);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

fn obj(pairs: Vec<(&str, JsonValue)>) -> JsonValue {
    let mut m = BTreeMap::new();
    for (k, v) in pairs {
        m.insert(k.to_string(), v);
    }
    JsonValue::Object(m)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    obj(vec![("ok", JsonValue::Bool(true)), ("result", result)])
}

pub fn err_response(msg: &str) -> JsonValue {
    obj(vec![
        ("ok", JsonValue::Bool(false)),
        ("error", JsonValue::Str(msg.to_string())),
    ])
}

fn contains_word_bounded(haystack_lower: &str, needle_lower: &str) -> bool {
    if needle_lower.is_empty() {
        return false;
    }
    let mut start = 0;
    while let Some(idx) = haystack_lower[start..].find(needle_lower) {
        let abs_idx = start + idx;
        let end_idx = abs_idx + needle_lower.len();
        let left_ok = if abs_idx == 0 {
            true
        } else {
            !haystack_lower[..abs_idx]
                .chars()
                .next_back()
                .is_some_and(|c| c.is_alphanumeric())
        };
        let right_ok = if end_idx == haystack_lower.len() {
            true
        } else {
            !haystack_lower[end_idx..]
                .chars()
                .next()
                .is_some_and(|c| c.is_alphanumeric())
        };
        if left_ok && right_ok {
            return true;
        }
        start = abs_idx + 1;
        while start < haystack_lower.len() && !haystack_lower.is_char_boundary(start) {
            start += 1;
        }
    }
    false
}

fn tokenize_words(text: &str) -> Vec<String> {
    let mut tokens = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        if ch.is_alphanumeric() {
            for lc in ch.to_lowercase() {
                cur.push(lc);
            }
        } else if !cur.is_empty() {
            tokens.push(std::mem::take(&mut cur));
        }
    }
    if !cur.is_empty() {
        tokens.push(cur);
    }
    tokens
}

fn split_sentences(text: &str) -> Vec<String> {
    let mut sentences = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        if ch == '.' || ch == '!' || ch == '?' {
            let trimmed = cur.trim();
            if !trimmed.is_empty() {
                sentences.push(trimmed.to_string());
            }
            cur.clear();
        } else {
            cur.push(ch);
        }
    }
    let trimmed = cur.trim();
    if !trimmed.is_empty() {
        sentences.push(trimmed.to_string());
    }
    sentences
}

const WEAK_HEDGING_MODALS: &[&str] = &[
    "maybe",
    "perhaps",
    "sort of",
    "kind of",
    "i guess",
    "hopefully",
    "just",
    "a little bit",
    "if possible",
    "sorry to bother",
    "might be able to",
    "try to",
];

const PASSIVE_AGGRESSIVE_PHRASES: &[&str] = &[
    "per my last email",
    "as previously stated",
    "as i already mentioned",
    "with all due respect",
    "not sure why",
    "clearly you",
    "obviously",
    "just checking in again",
    "friendly reminder",
    "going forward",
    "thanks in advance",
    "hope that helps",
];

const AMBIGUITY_PHRASES: &[&str] = &[
    "soon",
    "asap",
    "around",
    "roughly",
    "somehow",
    "things",
    "stuff",
    "various",
    "several",
    "etc",
    "tbd",
    "at your earliest convenience",
];

const ESCALATION_TRIGGERS: &[&str] = &[
    "unacceptable",
    "ridiculous",
    "demand",
    "ultimatum",
    "never",
    "always",
    "incompetent",
    "breach",
    "lawsuit",
    "legal action",
    "last warning",
    "walk away",
    "non-negotiable",
    "either you",
];

const STRONG_COMMITMENT_MARKERS: &[&str] = &[
    "must",
    "always",
    "guaranteed",
    "definitely",
    "committed",
    "100%",
    "non-negotiable",
    "will deliver",
];

const HEDGING_WITHDRAWAL_MARKERS: &[&str] = &[
    "maybe",
    "cannot guarantee",
    "not sure",
    "might",
    "subject to change",
    "no commitment",
    "unlikely",
    "impossible",
];

const COOPERATIVE_MARKERS: &[&str] = &[
    "agree",
    "accept",
    "approve",
    "support",
    "partner",
    "collaborate",
];

const ADVERSARIAL_MARKERS: &[&str] = &[
    "reject",
    "refuse",
    "decline",
    "oppose",
    "veto",
    "terminate",
];

fn make_finding(code: &str, severity: &str, message: &str) -> JsonValue {
    obj(vec![
        ("code", JsonValue::Str(code.to_string())),
        ("severity", JsonValue::Str(severity.to_string())),
        ("message", JsonValue::Str(message.to_string())),
    ])
}

pub fn lint_negotiation_prep(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let prep = payload
        .get("prep")
        .and_then(JsonValue::as_object)
        .unwrap_or(payload);

    let mut findings: Vec<JsonValue> = Vec::new();
    let mut score: f64 = 100.0;

    // 1. BATNA validation
    let has_batna = match prep.get("batna") {
        Some(JsonValue::Str(s)) => !s.trim().is_empty(),
        Some(JsonValue::Int(_)) | Some(JsonValue::Float(_)) => true,
        Some(JsonValue::Object(m)) => !m.is_empty(),
        _ => false,
    };
    if !has_batna {
        score -= 30.0;
        findings.push(make_finding(
            "MISSING_BATNA",
            "error",
            "BATNA is missing or empty; define a concrete walk-away alternative before negotiating.",
        ));
    }

    // 2. Reservation price & Target anchor validation
    let reservation = prep.get("reservation_price").and_then(JsonValue::as_f64);
    let anchor = prep.get("target_anchor").and_then(JsonValue::as_f64);
    let role = prep
        .get("role")
        .and_then(JsonValue::as_str)
        .unwrap_or("seller")
        .trim()
        .to_lowercase();

    if reservation.is_none() {
        score -= 25.0;
        findings.push(make_finding(
            "MISSING_RESERVATION_PRICE",
            "error",
            "Reservation price is missing; set a numeric walk-away threshold.",
        ));
    }
    if anchor.is_none() {
        score -= 20.0;
        findings.push(make_finding(
            "MISSING_TARGET_ANCHOR",
            "error",
            "Target anchor is missing; set an opening/target numeric anchor.",
        ));
    }
    if let (Some(res_p), Some(anc_p)) = (reservation, anchor) {
        if role == "buyer" {
            if anc_p > res_p {
                score -= 25.0;
                findings.push(make_finding(
                    "ANCHOR_RESERVATION_INVERSION",
                    "error",
                    "Buyer target_anchor exceeds reservation_price; anchor must be <= walk-away maximum.",
                ));
            }
        } else if anc_p < res_p {
            score -= 25.0;
            findings.push(make_finding(
                "ANCHOR_RESERVATION_INVERSION",
                "error",
                "Seller target_anchor is below reservation_price; anchor must be >= walk-away minimum.",
            ));
        }
    }

    // 3. Concession reciprocity
    let mut our_concessions: f64 = 0.0;
    let mut their_concessions: f64 = 0.0;
    let mut unreciprocated_streak: usize = 0;
    let mut max_unreciprocated_streak: usize = 0;
    let mut non_diminishing = false;
    let mut numeric_steps: Vec<f64> = Vec::new();

    if let Some(concs) = prep.get("concessions").and_then(JsonValue::as_array) {
        for item in concs {
            if let Some(m) = item.as_object() {
                let party = m
                    .get("party")
                    .and_then(JsonValue::as_str)
                    .unwrap_or("us")
                    .trim()
                    .to_lowercase();
                let delta = m
                    .get("delta")
                    .and_then(JsonValue::as_f64)
                    .unwrap_or(0.0)
                    .abs();
                if party == "them" || party == "counterparty" {
                    their_concessions += delta;
                    unreciprocated_streak = 0;
                } else {
                    our_concessions += delta;
                    unreciprocated_streak += 1;
                    if unreciprocated_streak > max_unreciprocated_streak {
                        max_unreciprocated_streak = unreciprocated_streak;
                    }
                }
            } else if let Some(v) = item.as_f64() {
                numeric_steps.push(v.abs());
            }
        }
        if numeric_steps.len() >= 2 {
            for i in 1..numeric_steps.len() {
                if numeric_steps[i] > numeric_steps[i - 1] {
                    non_diminishing = true;
                    break;
                }
            }
        }
    }

    let reciprocity_ratio = if our_concessions == 0.0 && their_concessions == 0.0 {
        1.0
    } else if our_concessions == 0.0 {
        1.0
    } else {
        their_concessions / our_concessions
    };

    if max_unreciprocated_streak >= 2 || (our_concessions > 0.0 && reciprocity_ratio < 0.5) {
        score -= 15.0;
        findings.push(make_finding(
            "CONCESSION_ASYMMETRY",
            "warning",
            "Concessions are unreciprocated or asymmetric; require a counterparty trade before conceding again.",
        ));
    }
    if non_diminishing {
        score -= 10.0;
        findings.push(make_finding(
            "NON_DIMINISHING_CONCESSIONS",
            "warning",
            "Concession steps are increasing rather than diminishing; taper concession sizes.",
        ));
    }

    // 4. Weak hedging modals in draft_text
    let draft_text = prep
        .get("draft_text")
        .and_then(JsonValue::as_str)
        .unwrap_or("");
    let draft_lower = draft_text.to_lowercase();
    let mut weak_modals_found: Vec<JsonValue> = Vec::new();
    for modal in WEAK_HEDGING_MODALS {
        if contains_word_bounded(&draft_lower, modal) {
            weak_modals_found.push(JsonValue::Str((*modal).to_string()));
        }
    }
    if !weak_modals_found.is_empty() {
        let penalty = (weak_modals_found.len() as f64 * 4.0).min(20.0);
        score -= penalty;
        findings.push(make_finding(
            "WEAK_HEDGING_MODALS",
            "warning",
            "Draft text contains weak hedging modals that erode anchoring authority.",
        ));
    }

    let clamped_score = round2(score.clamp(0.0, 100.0));
    let has_error = findings.iter().any(|f| {
        f.as_object()
            .and_then(|m| m.get("severity"))
            .and_then(JsonValue::as_str)
            == Some("error")
    });

    obj(vec![
        ("passed", JsonValue::Bool(!has_error)),
        ("readiness_score_0_100", JsonValue::Float(clamped_score)),
        (
            "concession_reciprocity_ratio",
            JsonValue::Float(round4(reciprocity_ratio)),
        ),
        ("weak_modals_found", JsonValue::Array(weak_modals_found)),
        ("finding_count", JsonValue::Int(findings.len() as i64)),
        ("findings", JsonValue::Array(findings)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn lint_rhetorical_tone(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let text = payload
        .get("text")
        .and_then(JsonValue::as_str)
        .unwrap_or("");
    let lower = text.to_lowercase();
    let words = tokenize_words(text);

    let mut findings: Vec<JsonValue> = Vec::new();
    let mut pa_hits: i64 = 0;
    let mut amb_hits: i64 = 0;
    let mut esc_hits: i64 = 0;

    for phrase in PASSIVE_AGGRESSIVE_PHRASES {
        if contains_word_bounded(&lower, phrase) {
            pa_hits += 1;
            findings.push(obj(vec![
                ("category", JsonValue::Str("passive_aggression".to_string())),
                ("phrase", JsonValue::Str((*phrase).to_string())),
                ("severity", JsonValue::Str("warning".to_string())),
            ]));
        }
    }
    for phrase in AMBIGUITY_PHRASES {
        if contains_word_bounded(&lower, phrase) {
            amb_hits += 1;
            findings.push(obj(vec![
                ("category", JsonValue::Str("ambiguity".to_string())),
                ("phrase", JsonValue::Str((*phrase).to_string())),
                ("severity", JsonValue::Str("info".to_string())),
            ]));
        }
    }
    for phrase in ESCALATION_TRIGGERS {
        if contains_word_bounded(&lower, phrase) {
            esc_hits += 1;
            findings.push(obj(vec![
                ("category", JsonValue::Str("escalation_trigger".to_string())),
                ("phrase", JsonValue::Str((*phrase).to_string())),
                ("severity", JsonValue::Str("error".to_string())),
            ]));
        }
    }

    let raw_risk = (pa_hits as f64 * 18.0) + (amb_hits as f64 * 8.0) + (esc_hits as f64 * 25.0);
    let risk_score = round2(raw_risk.clamp(0.0, 100.0));
    let tone_health = round2(100.0 - risk_score);

    obj(vec![
        ("word_count", JsonValue::Int(words.len() as i64)),
        ("passive_aggression_hits", JsonValue::Int(pa_hits)),
        ("ambiguity_hits", JsonValue::Int(amb_hits)),
        ("escalation_hits", JsonValue::Int(esc_hits)),
        ("total_findings", JsonValue::Int(findings.len() as i64)),
        ("risk_score_0_100", JsonValue::Float(risk_score)),
        ("tone_health_0_100", JsonValue::Float(tone_health)),
        ("findings", JsonValue::Array(findings)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

fn analyze_speaker_turns(turns: &[String]) -> (BTreeSet<String>, f64, f64) {
    let mut vocab = BTreeSet::new();
    let mut total_words: usize = 0;
    let mut total_sentences: usize = 0;
    let mut total_questions: usize = 0;

    for turn in turns {
        let tokens = tokenize_words(turn);
        total_words += tokens.len();
        for tok in tokens {
            vocab.insert(tok);
        }
        let sents = split_sentences(turn);
        total_sentences += sents.len();
        total_questions += turn.chars().filter(|c| *c == '?').count();
    }

    let avg_sent_len = if total_sentences == 0 {
        0.0
    } else {
        total_words as f64 / total_sentences as f64
    };
    let q_rate = if total_sentences == 0 {
        0.0
    } else {
        (total_questions as f64 / total_sentences as f64).clamp(0.0, 1.0)
    };
    (vocab, avg_sent_len, q_rate)
}

pub fn score_accommodation_convergence(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let turns_a: Vec<String> = payload
        .get("speaker_a_turns")
        .and_then(JsonValue::as_array)
        .map(|arr| {
            arr.iter()
                .filter_map(JsonValue::as_str)
                .map(str::to_string)
                .collect()
        })
        .unwrap_or_default();
    let turns_b: Vec<String> = payload
        .get("speaker_b_turns")
        .and_then(JsonValue::as_array)
        .map(|arr| {
            arr.iter()
                .filter_map(JsonValue::as_str)
                .map(str::to_string)
                .collect()
        })
        .unwrap_or_default();

    let (vocab_a, avg_len_a, q_rate_a) = analyze_speaker_turns(&turns_a);
    let (vocab_b, avg_len_b, q_rate_b) = analyze_speaker_turns(&turns_b);

    let union_len = vocab_a.union(&vocab_b).count();
    let lexical_jaccard = if union_len == 0 {
        0.0
    } else {
        vocab_a.intersection(&vocab_b).count() as f64 / union_len as f64
    };

    let max_len = avg_len_a.max(avg_len_b);
    let sentence_length_ratio = if max_len == 0.0 {
        1.0
    } else {
        avg_len_a.min(avg_len_b) / max_len
    };

    let question_rate_convergence = (1.0 - (q_rate_a - q_rate_b).abs()).clamp(0.0, 1.0);

    let convergence_score = round2(
        (0.40 * lexical_jaccard + 0.35 * sentence_length_ratio + 0.25 * question_rate_convergence)
            * 100.0,
    );
    let mode = if convergence_score >= 65.0 {
        "convergent"
    } else if convergence_score >= 35.0 {
        "neutral"
    } else {
        "divergent"
    };

    obj(vec![
        ("speaker_a_avg_sentence_len", JsonValue::Float(round2(avg_len_a))),
        ("speaker_b_avg_sentence_len", JsonValue::Float(round2(avg_len_b))),
        ("speaker_a_question_rate", JsonValue::Float(round4(q_rate_a))),
        ("speaker_b_question_rate", JsonValue::Float(round4(q_rate_b))),
        ("lexical_jaccard", JsonValue::Float(round4(lexical_jaccard))),
        (
            "sentence_length_ratio",
            JsonValue::Float(round4(sentence_length_ratio)),
        ),
        (
            "question_rate_convergence",
            JsonValue::Float(round4(question_rate_convergence)),
        ),
        (
            "convergence_score_0_100",
            JsonValue::Float(convergence_score),
        ),
        ("accommodation_mode", JsonValue::Str(mode.to_string())),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn detect_stance_dissonance(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let statements: Vec<String> = payload
        .get("statements")
        .and_then(JsonValue::as_array)
        .map(|arr| {
            arr.iter()
                .filter_map(JsonValue::as_str)
                .map(str::to_string)
                .collect()
        })
        .unwrap_or_default();

    let mut commit_indices: Vec<usize> = Vec::new();
    let mut hedge_indices: Vec<usize> = Vec::new();
    let mut coop_indices: Vec<usize> = Vec::new();
    let mut adv_indices: Vec<usize> = Vec::new();

    for (idx, stmt) in statements.iter().enumerate() {
        let lower = stmt.to_lowercase();
        if STRONG_COMMITMENT_MARKERS
            .iter()
            .any(|m| contains_word_bounded(&lower, m))
        {
            commit_indices.push(idx);
        }
        if HEDGING_WITHDRAWAL_MARKERS
            .iter()
            .any(|m| contains_word_bounded(&lower, m))
        {
            hedge_indices.push(idx);
        }
        if COOPERATIVE_MARKERS
            .iter()
            .any(|m| contains_word_bounded(&lower, m))
        {
            coop_indices.push(idx);
        }
        if ADVERSARIAL_MARKERS
            .iter()
            .any(|m| contains_word_bounded(&lower, m))
        {
            adv_indices.push(idx);
        }
    }

    let mut contradictions: Vec<JsonValue> = Vec::new();
    if !commit_indices.is_empty() && !hedge_indices.is_empty() {
        contradictions.push(obj(vec![
            ("type", JsonValue::Str("commitment_vs_hedging".to_string())),
            ("statement_a_idx", JsonValue::Int(commit_indices[0] as i64)),
            ("statement_b_idx", JsonValue::Int(hedge_indices[0] as i64)),
            (
                "detail",
                JsonValue::Str(
                    "Absolute commitment markers co-occur with hedging/withdrawal markers."
                        .to_string(),
                ),
            ),
        ]));
    }
    if !coop_indices.is_empty() && !adv_indices.is_empty() {
        contradictions.push(obj(vec![
            (
                "type",
                JsonValue::Str("cooperative_vs_adversarial".to_string()),
            ),
            ("statement_a_idx", JsonValue::Int(coop_indices[0] as i64)),
            ("statement_b_idx", JsonValue::Int(adv_indices[0] as i64)),
            (
                "detail",
                JsonValue::Str(
                    "Cooperative agreement stance co-occurs with adversarial rejection markers."
                        .to_string(),
                ),
            ),
        ]));
    }

    let total_stance_hits = commit_indices.len() + hedge_indices.len();
    let commitment_ratio = if total_stance_hits == 0 {
        0.5
    } else {
        commit_indices.len() as f64 / total_stance_hits as f64
    };
    let dissonance_score = round2((contradictions.len() as f64 * 45.0).clamp(0.0, 100.0));

    obj(vec![
        ("statement_count", JsonValue::Int(statements.len() as i64)),
        (
            "dissonance_detected",
            JsonValue::Bool(!contradictions.is_empty()),
        ),
        (
            "dissonance_score_0_100",
            JsonValue::Float(dissonance_score),
        ),
        (
            "commitment_ratio",
            JsonValue::Float(round4(commitment_ratio)),
        ),
        ("contradictions", JsonValue::Array(contradictions)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

fn score_pillar(points: &[String], keywords: &[&str], check_digits: bool) -> f64 {
    let non_empty: Vec<&String> = points.iter().filter(|s| !s.trim().is_empty()).collect();
    if non_empty.is_empty() {
        return 0.0;
    }
    let base: f64 = match non_empty.len() {
        1 => 55.0,
        2 => 75.0,
        _ => 85.0,
    };
    let joined = non_empty
        .iter()
        .map(|s| s.to_lowercase())
        .collect::<Vec<_>>()
        .join(" ");
    let has_kw = keywords
        .iter()
        .any(|kw| contains_word_bounded(&joined, kw));
    let has_digit = check_digits && joined.chars().any(|c| c.is_ascii_digit());
    let bonus = if has_kw || has_digit { 15.0 } else { 0.0 };
    (base + bonus).clamp(0.0, 100.0)
}

pub fn compile_influence_brief(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let brief = payload
        .get("brief")
        .and_then(JsonValue::as_object)
        .unwrap_or(payload);

    let audience = brief
        .get("audience")
        .and_then(JsonValue::as_str)
        .unwrap_or("Executive Stakeholder")
        .trim();
    let objective = brief
        .get("objective")
        .and_then(JsonValue::as_str)
        .unwrap_or("")
        .trim();
    let cta = brief
        .get("call_to_action")
        .and_then(JsonValue::as_str)
        .unwrap_or("")
        .trim();

    let extract_list = |key: &str| -> Vec<String> {
        brief
            .get(key)
            .and_then(JsonValue::as_array)
            .map(|arr| {
                arr.iter()
                    .filter_map(JsonValue::as_str)
                    .map(|s| s.trim().to_string())
                    .filter(|s| !s.is_empty())
                    .collect()
            })
            .unwrap_or_default()
    };

    let ethos = extract_list("ethos_points");
    let pathos = extract_list("pathos_points");
    let logos = extract_list("logos_points");

    let ethos_score = score_pillar(
        &ethos,
        &["experience", "track record", "certified", "trust", "audit", "proven"],
        false,
    );
    let pathos_score = score_pillar(
        &pathos,
        &["team", "customer", "risk", "relief", "protect", "mission", "impact"],
        false,
    );
    let logos_score = score_pillar(
        &logos,
        &["roi", "percent", "data", "benchmark", "cost", "latency"],
        true,
    );

    let mut missing_pillars: Vec<JsonValue> = Vec::new();
    if ethos_score == 0.0 {
        missing_pillars.push(JsonValue::Str("ethos".to_string()));
    }
    if pathos_score == 0.0 {
        missing_pillars.push(JsonValue::Str("pathos".to_string()));
    }
    if logos_score == 0.0 {
        missing_pillars.push(JsonValue::Str("logos".to_string()));
    }

    let mean_pillar = (ethos_score + pathos_score + logos_score) / 3.0;
    let balance_penalty = missing_pillars.len() as f64 * 20.0;
    let balance_score = round2((mean_pillar - balance_penalty).clamp(0.0, 100.0));
    let cta_bonus = if !objective.is_empty() && !cta.is_empty() {
        10.0
    } else {
        0.0
    };
    let overall_readiness = round2((balance_score * 0.9 + cta_bonus).clamp(0.0, 100.0));

    let format_bullets = |items: &[String]| -> String {
        if items.is_empty() {
            "- (none provided)".to_string()
        } else {
            items
                .iter()
                .map(|s| format!("- {s}"))
                .collect::<Vec<_>>()
                .join("\n")
        }
    };

    let compiled_md = format!(
        "# Influence Brief\n**Audience:** {aud}\n**Objective:** {obj_s}\n\n## Ethos (Credibility)\n{eth}\n\n## Pathos (Stakes & Alignment)\n{pat}\n\n## Logos (Evidence & Metrics)\n{log}\n\n## Call to Action\n{cta_s}\n",
        aud = if audience.is_empty() { "Executive Stakeholder" } else { audience },
        obj_s = if objective.is_empty() { "(unspecified)" } else { objective },
        eth = format_bullets(&ethos),
        pat = format_bullets(&pathos),
        log = format_bullets(&logos),
        cta_s = if cta.is_empty() { "(unspecified)" } else { cta },
    );

    obj(vec![
        ("ethos_score", JsonValue::Float(round2(ethos_score))),
        ("pathos_score", JsonValue::Float(round2(pathos_score))),
        ("logos_score", JsonValue::Float(round2(logos_score))),
        ("balance_score_0_100", JsonValue::Float(balance_score)),
        ("overall_readiness_0_100", JsonValue::Float(overall_readiness)),
        ("missing_pillars", JsonValue::Array(missing_pillars)),
        ("compiled_markdown", JsonValue::Str(compiled_md)),
        ("backend", JsonValue::Str("rust".to_string())),
    ])
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = map.get("op").and_then(JsonValue::as_str) else {
        return err_response("Missing string field 'op'");
    };
    let empty_payload = BTreeMap::new();
    let payload = map
        .get("payload")
        .and_then(JsonValue::as_object)
        .unwrap_or(&empty_payload);

    match op {
        "ping" => ok_response(obj(vec![
            ("pong", JsonValue::Bool(true)),
            ("worker", JsonValue::Str("comm-nego-worker".to_string())),
            ("forbid_unsafe", JsonValue::Bool(true)),
        ])),
        "lint_negotiation_prep" => ok_response(lint_negotiation_prep(payload)),
        "lint_rhetorical_tone" => ok_response(lint_rhetorical_tone(payload)),
        "score_accommodation_convergence" => {
            ok_response(score_accommodation_convergence(payload))
        }
        "detect_stance_dissonance" => ok_response(detect_stance_dissonance(payload)),
        "compile_influence_brief" => ok_response(compile_influence_brief(payload)),
        other => err_response(&format!("Unknown op '{other}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::json::parse_json;

    #[test]
    fn test_ping() {
        let req = parse_json(r#"{"op":"ping","payload":{}}"#).unwrap();
        let resp = dispatch_request(&req);
        assert_eq!(resp.as_object().unwrap().get("ok"), Some(&JsonValue::Bool(true)));
    }

    #[test]
    fn test_lint_negotiation_prep_valid_and_invalid() {
        let valid_req = parse_json(
            r#"{"op":"lint_negotiation_prep","payload":{"batna":"Alternative vendor at $95k","reservation_price":100000,"target_anchor":125000,"role":"seller","concessions":[{"party":"us","delta":5000},{"party":"them","delta":5000}],"draft_text":"We propose $125,000 for the annual license."}}"#,
        )
        .unwrap();
        let res = dispatch_request(&valid_req);
        let inner = res.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(inner.get("passed"), Some(&JsonValue::Bool(true)));
        assert_eq!(inner.get("readiness_score_0_100"), Some(&JsonValue::Float(100.0)));

        let invalid_req = parse_json(
            r#"{"op":"lint_negotiation_prep","payload":{"batna":"","reservation_price":100,"target_anchor":80,"role":"seller","draft_text":"Maybe we can just try to lower it."}}"#,
        )
        .unwrap();
        let res2 = dispatch_request(&invalid_req);
        let inner2 = res2.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(inner2.get("passed"), Some(&JsonValue::Bool(false)));
    }

    #[test]
    fn test_rhetorical_tone_and_accommodation() {
        let tone_req = parse_json(
            r#"{"op":"lint_rhetorical_tone","payload":{"text":"Per my last email, this delay is unacceptable and we need it ASAP."}}"#,
        )
        .unwrap();
        let tone_res = dispatch_request(&tone_req);
        let t_inner = tone_res.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(t_inner.get("passive_aggression_hits"), Some(&JsonValue::Int(1)));
        assert_eq!(t_inner.get("escalation_hits"), Some(&JsonValue::Int(1)));
        assert_eq!(t_inner.get("ambiguity_hits"), Some(&JsonValue::Int(1)));

        let acc_req = parse_json(
            r#"{"op":"score_accommodation_convergence","payload":{"speaker_a_turns":["How do we align on delivery timeline?"],"speaker_b_turns":["How do we align on delivery timeline?"]}}"#,
        )
        .unwrap();
        let acc_res = dispatch_request(&acc_req);
        let a_inner = acc_res.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(a_inner.get("convergence_score_0_100"), Some(&JsonValue::Float(100.0)));
        assert_eq!(
            a_inner.get("accommodation_mode"),
            Some(&JsonValue::Str("convergent".to_string()))
        );
    }

    #[test]
    fn test_stance_and_brief() {
        let stance_req = parse_json(
            r#"{"op":"detect_stance_dissonance","payload":{"statements":["We are committed and guaranteed to deliver.","However, this is subject to change and we cannot guarantee it."]}}"#,
        )
        .unwrap();
        let stance_res = dispatch_request(&stance_req);
        let s_inner = stance_res.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(s_inner.get("dissonance_detected"), Some(&JsonValue::Bool(true)));

        let brief_req = parse_json(
            r#"{"op":"compile_influence_brief","payload":{"audience":"VP Engineering","objective":"Approve Q3 rollout","ethos_points":["Proven 99.99% uptime track record"],"pathos_points":["Protects on-call team from burnout"],"logos_points":["Reduces latency by 42% and saves $120k"],"call_to_action":"Sign off by Friday"}}"#,
        )
        .unwrap();
        let brief_res = dispatch_request(&brief_req);
        let b_inner = brief_res.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(b_inner.get("overall_readiness_0_100"), Some(&JsonValue::Float(73.0)));
    }
}
