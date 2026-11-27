use hayagriva::archive::{ArchivedStyle, locales};
use hayagriva::citationberg::json::Item;
use hayagriva::citationberg::taxonomy::Locator;
use hayagriva::citationberg::{IndependentStyle, LocaleCode, Style};
use hayagriva::{
    BibliographyDriver, BibliographyRequest, BufWriteFormat, CitationItem, CitationRequest, CitePurpose,
    ElemChildren, LocatorPayload, SpecificLocator,
};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use serde::Deserialize;
use serde_json::{Value, json};

const HAYAGRIVA_VERSION: &str = "0.10.1";

#[derive(Deserialize)]
struct CiteRef {
    id: String,
    #[serde(default)]
    locator: Option<String>,
    #[serde(default)]
    label: Option<String>,
    #[serde(default, rename = "suppress-author")]
    suppress_author: bool,
    #[serde(default)]
    prefix: Option<String>,
    #[serde(default)]
    suffix: Option<String>,
}

#[derive(Deserialize)]
struct Citation {
    items: Vec<CiteRef>,
}

fn fail(msg: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(msg.to_string())
}

fn write(children: &ElemChildren, format: BufWriteFormat) -> PyResult<String> {
    let mut out = String::new();
    children.write_buf(&mut out, format).map_err(fail)?;
    Ok(out)
}

#[pyfunction]
fn engine_version() -> String {
    format!("hayagriva {HAYAGRIVA_VERSION}")
}

#[pyfunction]
fn styles() -> Vec<String> {
    let mut names: Vec<String> = ArchivedStyle::all()
        .iter()
        .flat_map(|s| s.names().iter().map(|n| n.to_string()))
        .collect();
    names.sort();
    names.dedup();
    names
}

#[pyfunction]
fn bundled_locales() -> Vec<String> {
    let mut codes: Vec<String> = locales().into_iter().filter_map(|l| l.lang.map(|c| c.0)).collect();
    codes.sort();
    codes.dedup();
    codes
}

#[pyfunction]
fn render(style: &str, locale: &str, items_json: &str, citations_json: &str) -> PyResult<String> {
    let archived = ArchivedStyle::by_name(style).ok_or_else(|| fail(format!("unknown style: {style}")))?;
    let independent = match archived.get() {
        Style::Independent(s) => s,
        _ => return Err(fail(format!("style is not independent: {style}"))),
    };
    render_independent(&independent, style, locale, items_json, citations_json)
}

#[pyfunction]
fn render_with_style(style_xml: &str, locale: &str, items_json: &str, citations_json: &str) -> PyResult<String> {
    let parsed = Style::from_xml(style_xml).map_err(|e| fail(format!("the style file does not parse as CSL: {e}")))?;
    let independent = match parsed {
        Style::Independent(s) => s,
        _ => {
            return Err(fail(
                "the style file is a dependent style, which only points at another style; give its parent style instead",
            ));
        }
    };
    let label = independent.info.title.value.clone();
    render_independent(&independent, &label, locale, items_json, citations_json)
}

fn render_independent(
    independent: &IndependentStyle,
    style: &str,
    locale: &str,
    items_json: &str,
    citations_json: &str,
) -> PyResult<String> {
    let items: Vec<Item> = serde_json::from_str(items_json).map_err(fail)?;
    let citations: Vec<Citation> = serde_json::from_str(citations_json).map_err(fail)?;
    let locale_files = locales();
    if !locale_files.iter().any(|l| l.lang.as_ref().is_some_and(|c| c.0 == locale)) {
        return Err(fail(format!("unknown locale: {locale}")));
    }
    let code = Some(LocaleCode(locale.to_string()));

    let mut parsed: Vec<Vec<(usize, Option<(Locator, String)>, bool)>> = Vec::with_capacity(citations.len());
    for cite in &citations {
        let mut row = Vec::with_capacity(cite.items.len());
        for r in &cite.items {
            let idx = items
                .iter()
                .position(|it| it.id().as_deref() == Some(r.id.as_str()))
                .ok_or_else(|| fail(format!("citation names unknown id: {}", r.id)))?;
            if r.prefix.is_some() || r.suffix.is_some() {
                return Err(fail(format!(
                    "a prefix or suffix on a citation item is not supported by the style engine: {}",
                    r.id
                )));
            }
            let loc = match &r.locator {
                Some(text) => {
                    let label = r.label.clone().unwrap_or_else(|| "page".to_string());
                    let kind: Locator = serde_json::from_value(Value::String(label.clone()))
                        .map_err(|_| fail(format!("unknown locator label: {label}")))?;
                    Some((kind, text.clone()))
                }
                None => None,
            };
            row.push((idx, loc, r.suppress_author));
        }
        parsed.push(row);
    }

    let mut driver = BibliographyDriver::new();
    for row in &parsed {
        let cite_items = row
            .iter()
            .map(|(idx, loc, suppress)| {
                let specific = loc
                    .as_ref()
                    .map(|(kind, text)| SpecificLocator(*kind, LocatorPayload::Str(text.as_str())));
                let purpose = suppress.then_some(CitePurpose::Year);
                CitationItem::new(&items[*idx], specific, None, false, purpose)
            })
            .collect();
        driver.citation(CitationRequest::new(cite_items, independent, code.clone(), &locale_files, None));
    }
    for item in &items {
        driver.citation(CitationRequest::new(
            vec![CitationItem::new(item, None, None, true, None)],
            independent,
            code.clone(),
            &locale_files,
            None,
        ));
    }
    let rendered = driver.finish(BibliographyRequest::new(independent, code.clone(), &locale_files));

    let mut cites = Vec::with_capacity(parsed.len());
    for c in rendered.citations.iter().take(parsed.len()) {
        cites.push(json!({
            "text": write(&c.citation, BufWriteFormat::Plain)?,
            "html": write(&c.citation, BufWriteFormat::Html)?,
        }));
    }
    let mut bib = Vec::new();
    if let Some(b) = &rendered.bibliography {
        for entry in &b.items {
            let mut text = String::new();
            let mut html = String::new();
            if let Some(first) = &entry.first_field {
                first.write_buf(&mut text, BufWriteFormat::Plain).map_err(fail)?;
                first.write_buf(&mut html, BufWriteFormat::Html).map_err(fail)?;
                text.push(' ');
                html.push(' ');
            }
            text.push_str(&write(&entry.content, BufWriteFormat::Plain)?);
            html.push_str(&write(&entry.content, BufWriteFormat::Html)?);
            bib.push(json!({ "id": entry.key, "text": text, "html": html }));
        }
    }
    Ok(json!({
        "engine": engine_version(),
        "style": style,
        "locale": locale,
        "citations": cites,
        "bibliography": bib,
    })
    .to_string())
}

#[pymodule]
fn formcite_style(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(engine_version, m)?)?;
    m.add_function(wrap_pyfunction!(styles, m)?)?;
    m.add_function(wrap_pyfunction!(render, m)?)?;
    m.add_function(wrap_pyfunction!(render_with_style, m)?)?;
    m.add_function(wrap_pyfunction!(bundled_locales, m)?)?;
    Ok(())
}
