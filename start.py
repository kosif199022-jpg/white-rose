import sys

if __name__ == "__main__":
    if sys.argv[1:2] == ["journey"]:  # رحلة الوردة: المتطلبات ← الفحص ← الخريطة ← ماذا تريد ← المقترح ← الموافقة
        from white_rose.journey_cli import main as journey_main
        raise SystemExit(journey_main(sys.argv[2:]))
    from white_rose.first_run import main
    raise SystemExit(main())
