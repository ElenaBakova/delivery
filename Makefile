PYTHON ?= python

.PHONY: generate-protos
generate-protos:
	$(PYTHON) -m grpc_tools.protoc \
		-I microarch/delivery/contracts=src/main/proto \
		--python_out=src/main/python \
		--pyi_out=src/main/python \
		--grpc_python_out=src/main/python \
		src/main/proto/*.proto
