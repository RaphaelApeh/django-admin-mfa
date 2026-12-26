doc:
	cd docs && make html
sort:
	isort src/admin_mfa/
# TODO
test:
	python runtest.py
