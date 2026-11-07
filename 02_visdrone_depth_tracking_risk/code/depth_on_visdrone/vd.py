"""Entry point for step 5 (depth on VisDrone), like run.py for the AerialMetric benchmark (Training Guide §21).

  python vd.py smoke         run every selected model on a few frames and check the outputs
  python vd.py resume-test   kill-and-resume test (stops after 3 frames, restarts, checks nothing is lost or doubled)
  python vd.py full          every model on every val + test-dev frame (resumable; start it detached from the notebook)
  python vd.py status        progress and time left
  python vd.py qc            quality checks, figures and report of the saved depth maps
  python vd.py step6 --split val|train   step 6: depth-only analysis with the ground-truth boxes (never test-dev)
"""
import argparse

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["smoke", "resume-test", "full", "status", "qc", "step6"])
    ap.add_argument("--split", choices=["val", "train"], help="step6 only")
    a = ap.parse_args()
    if a.stage == "step6":
        from visdrone.step6 import main as m6
        m6(a.split or "val")
    elif a.stage == "qc":
        from visdrone.qc import main
        main()
    else:
        from visdrone import runner
        {"smoke": runner.smoke, "resume-test": runner.resume_test, "full": runner.full, "status": runner.status}[a.stage]()
