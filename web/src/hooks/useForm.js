import { useCallback, useState } from "react";

// Small reusable form-state hook.
export function useForm(initial) {
  const [values, setValues] = useState(initial);
  const onChange = useCallback((e) => {
    const { name, value, type, checked } = e.target;
    setValues((v) => ({ ...v, [name]: type === "checkbox" ? checked : value }));
  }, []);
  const reset = useCallback(() => setValues(initial), [initial]);
  return { values, setValues, onChange, reset };
}
