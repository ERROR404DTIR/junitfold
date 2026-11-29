#!/usr/bin/env python3
"""Aggregate JUnit XML reports without requiring a test framework."""
import argparse, collections, html, json, sys, xml.etree.ElementTree as ET
from pathlib import Path

def load_cases(path):
    root=ET.parse(path).getroot()
    suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    cases=[]
    for suite in suites:
        for case in suite.findall("testcase"):
            status="passed"
            if case.find("error") is not None: status="error"
            elif case.find("failure") is not None: status="failed"
            elif case.find("skipped") is not None: status="skipped"
            cases.append({"suite":suite.get("name",""),"classname":case.get("classname",""),
                          "name":case.get("name","unnamed"),"time":float(case.get("time","0") or 0),"status":status})
    return cases

def aggregate(paths):
    cases=[]; errors=[]
    for path in paths:
        try:
            rows=load_cases(path)
            for row in rows: row["file"]=str(path)
            cases.extend(rows)
        except (OSError,ET.ParseError,ValueError) as exc: errors.append({"file":str(path),"error":str(exc)})
    counts=collections.Counter(c["status"] for c in cases)
    keys=[(c["classname"],c["name"]) for c in cases]
    duplicates=[{"classname":k[0],"name":k[1],"count":v} for k,v in collections.Counter(keys).items() if v>1]
    return {"total":len(cases),"passed":counts["passed"],"failed":counts["failed"],"errors":counts["error"],
            "skipped":counts["skipped"],"duration_seconds":round(sum(c["time"] for c in cases),3),
            "duplicate_cases":duplicates,"parse_errors":errors,"cases":cases}

def self_test():
    xml='<testsuite name="sample"><testcase classname="A" name="ok"/><testcase classname="A" name="bad"><failure/></testcase><testcase name="skip"><skipped/></testcase></testsuite>'
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/"report.xml"; f.write_text(xml)
        result=aggregate([f])
        assert (result["total"],result["passed"],result["failed"],result["skipped"])==(3,1,1,1)
    print("junitfold self-test: OK")

def main():
    p=argparse.ArgumentParser(description="Merge JUnit XML reports into a single test summary.")
    p.add_argument("paths",nargs="+"); p.add_argument("--json",action="store_true"); p.add_argument("--html")
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test: self_test(); return 0
    files=[]
    for item in a.paths:
        path=Path(item)
        files.extend(sorted(path.rglob("*.xml")) if path.is_dir() else [path])
    result=aggregate(files)
    if a.json: print(json.dumps(result,indent=2))
    else: print(f'Total {result["total"]}: {result["passed"]} passed, {result["failed"]} failed, {result["errors"]} errors, {result["skipped"]} skipped')
    if a.html:
        rows="".join(f'<tr><td>{html.escape(c["classname"])}</td><td>{html.escape(c["name"])}</td><td>{c["status"]}</td></tr>' for c in result["cases"])
        page=f'<!doctype html><meta charset="utf-8"><title>JUnit summary</title><h1>JUnit summary</h1><p>{result["total"]} tests; {result["failed"]} failed; {result["errors"]} errors</p><table><tr><th>Class</th><th>Test</th><th>Status</th></tr>{rows}</table>'
        Path(a.html).write_text(page,encoding="utf-8")
    return 1 if result["failed"] or result["errors"] or result["parse_errors"] else 0
if __name__=="__main__": raise SystemExit(main())
