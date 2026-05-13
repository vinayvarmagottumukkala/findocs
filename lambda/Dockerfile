FROM public.ecr.aws/lambda/python:3.11

# Copy package code
COPY pyproject.toml ${LAMBDA_TASK_ROOT}/
COPY src/ ${LAMBDA_TASK_ROOT}/src/
COPY lambda/handler.py ${LAMBDA_TASK_ROOT}/handler.py

# Install dependencies into the Lambda runtime directory
WORKDIR ${LAMBDA_TASK_ROOT}
RUN pip install --no-cache-dir -e .

# Lambda will call handler.lambda_handler
CMD ["handler.lambda_handler"]
