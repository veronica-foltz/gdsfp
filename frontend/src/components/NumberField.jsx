export default function NumberField({
  label,
  name,
  value,
  onChange,
  min,
  max,
  step = "any",
}) {
  return (
    <label>
      {label}

      <input
        type="number"
        name={name}
        value={value}
        onChange={(event) =>
          onChange(name, event.target.value)
        }
        min={min}
        max={max}
        step={step}
        required
      />
    </label>
  );
}