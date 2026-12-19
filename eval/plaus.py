# can a flow even be the attack its label says? run: python -m eval.plaus
import json
import pandas as pd

from ids.feats import RAW

HTTP = {80, 8080, 8000}


# a necessary condition only: passing it does not make the label right
def plausible(sub, proto, service, port):
    if sub == "benign":
        return True
    if sub == "icmp":
        return proto == "icmp"
    if sub in ("udp", "portscan_udp"):
        return proto == "udp"
    if sub in ("syn", "tcp_ack", "portscan_tcp", "os_fingerprinting"):
        return proto == "tcp"
    if sub in ("slowloris", "http_flood", "dir_bruteforce", "sql_injection", "xss"):
        return proto == "tcp" and (service == "http" or port in HTTP)
    if sub == "ssh":
        return proto == "tcp" and (service == "ssh" or port == 22)
    if sub == "ftp":
        return proto == "tcp" and (service == "ftp" or port == 21)
    return True


def share(df, sub, proto, svc, port):
    ok = [plausible(*r) for r in zip(df[sub], df[proto], df[svc], df[port])]
    df = df.assign(ok=ok)
    return df.groupby(sub).ok.agg(["mean", "size"]).round(4)


def main():
    raw = pd.read_csv(RAW, usecols=["attack_type", "proto", "service", "dst_port"], low_memory=False)
    raw["attack_type"] = raw.attack_type.str.lower()
    test = pd.read_parquet("data/proc/test.parquet", columns=["subtype", "proto", "service", "dst_port"])
    a = share(raw, "attack_type", "proto", "service", "dst_port")
    b = share(test, "subtype", "proto", "service", "dst_port")
    out = {"rule": "icmp->proto icmp; udp floods/scans->udp; syn/ack/tcp scans->tcp; "
                   "web attacks->tcp and http or port 80/8080/8000; ssh->tcp and ssh or 22; ftp->tcp and ftp or 21",
           "raw": {k: {"plausible": float(r["mean"]), "rows": int(r["size"])} for k, r in a.iterrows()},
           "test_unique": {k: {"plausible": float(r["mean"]), "rows": int(r["size"])} for k, r in b.iterrows()}}
    att = test[test.subtype != "benign"]
    out["test_unique_attack_plausible"] = round(float(share(att, "subtype", "proto", "service", "dst_port")
                                                      .eval("mean*size").sum() / len(att)), 4)

    # what kind of flows the detector's two biggest error groups are
    sc = pd.read_parquet("results/detector/test_scores.parquet", columns=["y", "pred"])
    t2 = test.assign(y=sc.y.values, pred=sc.pred.values)
    out["detector_errors"] = {}
    for a_, b_ in [("benign", "dos"), ("bruteforce", "dos")]:
        g = t2[(t2.y == a_) & (t2.pred == b_)]
        dns = g.service.eq("dns") | g.dst_port.isin([53, 5353, 3478])
        out["detector_errors"][f"{a_}->{b_}"] = {"rows": len(g), "dns_or_stun": round(float(dns.mean()), 3),
                                                 "port_443": round(float(g.dst_port.eq(443).mean()), 3)}
    print(out["detector_errors"])

    lab = json.load(open("cases/labels.json"))
    pool = pd.read_parquet("data/proc/pool.parquet").set_index("rid")
    for c, v in lab.items():
        r = pool.loc[v["record_id"]]
        v["plausible"] = plausible(v["subtype"], r.proto, r.service, int(r.dst_port))
    json.dump(lab, open("cases/labels.json", "w"), indent=1)
    out["cases_implausible"] = [c for c, v in lab.items() if not v["plausible"]]

    json.dump(out, open("results/detector/plausibility.json", "w"), indent=1)
    print(pd.concat({"raw": a, "test": b}, axis=1).to_string())
    print("attack rows plausible (test):", out["test_unique_attack_plausible"])
    print("implausible cases:", out["cases_implausible"])


if __name__ == "__main__":
    main()
