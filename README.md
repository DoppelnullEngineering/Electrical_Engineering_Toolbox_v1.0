# Electrical Engineering Toolbox 1.0

Windows 10/11 x64: open ElectricalEngineeringToolbox.exe. The unsigned launcher extracts the included Python 3.13.12 runtime to a temporary directory. Windows may show a reputation warning. Python license is included in the embedded archive.
Ubuntu: extract the source archive, open a terminal in the extracted folder and run python3 app.py (Python 3.9+). On Windows with Python installed use py app.py.

Keep the terminal open. If the browser does not open, visit the printed loopback address. Press Ctrl+C in the terminal to stop. No external services required.

Select a module and calculation. Replace sample values in the indicated units. Results update automatically. Decimal commas and points are supported. Formula symbols generally assume SI units unless the conversion is shown. Estimates are educational. Check applicable standards, manufacturer limits and datasheets independently. Material references are reading leads, not verified citations for each value. Conductivity is approximately reciprocal resistivity. Edit the UTF-8 pipe-delimited materials.csv and restart the source version to extend the catalog.

Build on Linux with Go 1.24 and zip: download python-3.13.12-embed-amd64.zip from python.org and run sh build.sh /path/to/python-3.13.12-embed-amd64.zip
